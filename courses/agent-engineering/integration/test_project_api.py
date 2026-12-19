"""Real loopback HTTP and server restart for the synthetic FastAPI capstones."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

TOKENS={
    "fixture-alpha-token-1234":{"tenant":"demo","user":"alpha"},
    "fixture-beta-token-12345":{"tenant":"demo","user":"beta"},
    "fixture-other-token-123":{"tenant":"other","user":"alpha"},
}
ALPHA=list(TOKENS)[0]
BETA=list(TOKENS)[1]
OTHER=list(TOKENS)[2]

class API(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir=Path(self.temp.name)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0)); self.port=sock.getsockname()[1]
        self.addCleanup(self.stop)
        self.start()

    def start(self):
        env={**os.environ,"AGENT_LAB_TOKENS_JSON":json.dumps(TOKENS),"AGENT_LAB_APP_DATA":str(self.dir)}
        self.proc=subprocess.Popen([sys.executable,"-m","labs.project_api","--port",str(self.port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        deadline=time.monotonic()+20
        while time.monotonic()<deadline:
            if self.proc.poll() is not None:
                raise AssertionError("API process exited during startup")
            try:
                if self.request("GET","/health",token=None)[0]==200:return
            except (URLError,OSError): pass
            time.sleep(.1)
        raise AssertionError("API did not start")

    def stop(self):
        if getattr(self,"proc",None) and self.proc.poll() is None:
            self.proc.terminate()
            try:self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill(); self.proc.wait()

    def request(self,method,path,body=None,token=ALPHA,sse=False):
        headers={}
        if token:headers["Authorization"]="Bearer "+token
        if body is not None:headers["Content-Type"]="application/json"
        req=Request(f"http://127.0.0.1:{self.port}"+path,method=method,headers=headers,data=json.dumps(body).encode() if body is not None else None)
        try:
            with urlopen(req,timeout=4) as r:
                raw=r.read()
                return r.status,raw.decode() if sse else (json.loads(raw) if raw else None)
        except HTTPError as e:
            with e:
                return e.code,json.loads(e.read())

    def create(self,app,token=ALPHA,saved=False):
        code,r=self.request("POST","/sessions",{"app":app,"use_saved_profile":saved},token)
        self.assertEqual(code,201)
        return r["session_id"]

    def turn(self,sid,rev,message="",fields=None,token=ALPHA,stream=False):
        return self.request("POST",f"/sessions/{sid}/"+("stream" if stream else "turn"),
                            {"expected_turn":rev,"message":message,"fields":fields or {}},token,sse=stream)

    def test_government_restart_sse_ownership(self):
        self.assertEqual(self.request("POST","/sessions",{"app":"government"},token=None)[0],401)
        self.assertEqual(self.request("POST","/sessions",{"app":"government","tenant":"fake"})[0],422)
        sid=self.create("government")
        code,r=self.turn(sid,0,"居住证怎么办")
        self.assertEqual((code,r["result"]["status"]),(200,"clarify"))
        self.stop();self.start()
        self.assertEqual(self.request("GET",f"/sessions/{sid}")[1]["turn"],1)
        code,stream=self.turn(sid,1,"示例市",stream=True)
        self.assertEqual(code,200)
        frames=[x for x in stream.strip().split("\n\n") if x]
        self.assertEqual(len(frames),2)
        self.assertTrue(frames[0].startswith("event: result\n"))
        self.assertTrue(frames[1].startswith("event: complete\n"))
        payload=json.loads(frames[0].split("data: ",1)[1])
        self.assertEqual(payload["result"]["citations"][0]["id"],"gov-demo-residence-2026")
        self.assertEqual(self.request("GET",f"/sessions/{sid}")[1]["turn"],2)
        self.assertEqual(self.turn(sid,1,"示例市")[0],409)
        for token in (BETA,OTHER):
            self.assertEqual(self.request("GET",f"/sessions/{sid}",token=token)[0],404)
            self.assertEqual(self.turn(sid,2,"示例市",token=token)[0],404)
        self.assertEqual(self.turn(sid,2,"问公积金",{"as_of":"incorrect"})[0],422)

    def test_jobs_preferences_and_isolation(self):
        profile={"role":"SRE","city":"示例市","degree":"大专","years":4,"skills":["Linux","Kubernetes"],"duties":["排障"],"certs":["CKA"],"min_salary":15}
        sid=self.create("jobs")
        self.assertEqual(self.turn(sid,0,"推荐岗位")[1]["result"]["status"],"clarify")
        r=self.turn(sid,1,fields=profile)[1]
        self.assertEqual(r["result"]["jobs"][0]["id"],"job-sre-a")
        # No implicit long-term consent.
        self.assertEqual(self.request("GET","/preferences/jobs")[1],{})
        self.assertEqual(self.request("PUT","/preferences/jobs",profile)[0],200)
        self.assertEqual(self.request("GET","/preferences/jobs",token=BETA)[1],{})
        self.assertEqual(self.request("GET","/preferences/jobs",token=OTHER)[1],{})
        self.stop();self.start()
        sid2=self.create("jobs",saved=True)
        self.assertEqual(self.turn(sid2,0,"推荐")[1]["result"]["jobs"][0]["id"],"job-sre-a")
        self.assertEqual(self.request("DELETE","/preferences/jobs")[0],204)
        sid3=self.create("jobs",saved=True)
        self.assertEqual(self.turn(sid3,0,"推荐")[1]["result"]["status"],"clarify")
        self.assertEqual(self.turn(sid3,1,"",{"years":-1})[0],422)
    def test_concurrent_revision_one_commit(self):
        from concurrent.futures import ThreadPoolExecutor
        sid=self.create("government")
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(self.turn,sid,0,"居住证",{"region":"示例市"}) for _ in range(2)]
            self.assertCountEqual([f.result()[0] for f in futures],[200,409])
        self.assertEqual(self.request("GET",f"/sessions/{sid}")[1]["turn"],1)
