"""Loopback wire-contract tests: real HTTP requests to a synthetic service."""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from labs.clients import WeKnoraClient, OpenAICompatible, ServiceError
from labs.rag import build_rag
from labs.model_tools import ModelToolDecision
from labs.react import build_react
from labs.live_verify import run_checks, main
from labs.streaming import parse_knowledge_chat, StreamProtocolError
from langchain_core.messages import ToolMessage

class Handler(BaseHTTPRequestHandler):
    requests = []
    def log_message(self, *_): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.requests.append((self.path, self.headers.get("X-API-Key"), self.headers.get("Authorization"), body))
        def respond(code, data, content_type="application/json"):
            raw = data if isinstance(data, bytes) else json.dumps(data).encode()
            self.send_response(code)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        if self.path == "/api/v1/knowledge-search":
            if self.headers.get("X-API-Key") != "fixture-key":
                return respond(403,{"success":False})
            q=body["query"]
            if q=="redirect":
                self.send_response(307)
                self.send_header("Location","/redirect-target")
                self.send_header("Content-Length","0")
                self.end_headers()
                return
            if q=="bad-json": return respond(200,b"{")
            if q=="throttle": return respond(429,{"success":False})
            if q=="missing":
                return respond(200,{"success":True,"data":[],"meta":{"rerank":{"outcome":"filtered"}}})
            return respond(200,{"success":True,"data":[{"id":"doc-1","knowledge_base_id":body["knowledge_base_ids"][0],"knowledge_title":"Fixture policy","content":"synthetic approved policy"}]})
        if self.path.startswith("/api/v1/knowledge-chat/"):
            if body["query"]=="wrong-content": return respond(200,{"success":True})
            if body["query"]=="truncated":
                data=[{"response_type":"answer","content":"part","done":True}]
            elif body["query"]=="error":
                data=[{"response_type":"error","content":"synthetic secret should not leak","done":True}]
            elif body["query"]=="output-limit":
                data=[{"response_type":"answer","content":"part","done":True,"data":{"truncated":True}},{"response_type":"complete","done":True}]
            else:
                data=[{"response_type":"answer","content":"part ","done":True},{"response_type":"answer","content":"two"},{"response_type":"complete","done":True}]
            sse=": heartbeat\r\n\r\n"+"".join("event: message\r\ndata: "+json.dumps(frame)+"\r\n\r\n" for frame in data)
            return respond(200,sse.encode(),"text/event-stream; charset=utf-8")
        if self.path=="/v1/chat/completions":
            if "tools" in body:
                if body["messages"][-1]["role"]=="tool":
                    return respond(200,{"choices":[{"finish_reason":"stop","message":{"content":"five"}}]})
                return respond(200,{"choices":[{"finish_reason":"tool_calls","message":{"content":None,"tool_calls":[{"type":"function","id":"call-1","function":{"name":"add_numbers","arguments":json.dumps({"a":2,"b":3})}}]}}]})
            if "response_format" in body:
                return respond(200,{"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"answer":"synthetic","citation_ids":["doc-1"]})}}]})
            return respond(200,{"choices":[{"finish_reason":"stop","message":{"content":"synthetic approved policy [doc-1]"}}]})
        return respond(404,{})

class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.server_thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.server_thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=5)
    def test_real_http_rag(self):
        kb=WeKnoraClient(self.url,"fixture-key")
        model=OpenAICompatible(self.url+"/v1","fake-model-key","fixture")
        result=build_rag(kb.knowledge_search,model.summarize,route=False).invoke({"question":"test","authorized":["kb"]})
        self.assertEqual(result["status"],"answered")
        self.assertEqual(result["answer"],"synthetic approved policy [doc-1]")
        self.assertEqual(Handler.requests[-2][1],"fixture-key")
        self.assertEqual(Handler.requests[-1][2],"Bearer fake-model-key")
    def test_tuning_and_diagnostics(self):
        kb=WeKnoraClient(self.url,"fixture-key")
        r=kb.search_report("missing",["kb"],match_count=5,rerank_enabled=False)
        self.assertEqual(r.rows,[])
        self.assertEqual(r.rerank_outcome,"filtered")
        self.assertEqual(Handler.requests[-1][3],{"query":"missing","knowledge_base_ids":["kb"],"match_count":5,"rerank":{"enabled":False}})
        with self.assertRaises(ValueError): kb.search_report("x",["kb"],match_count=0)
    def test_http_error(self):
        for query,key,expected in [("x","bad-key","HTTP 403"),("throttle","fixture-key","HTTP 429"),("bad-json","fixture-key","invalid JSON response")]:
            with self.subTest(query=query):
                with self.assertRaisesRegex(ServiceError,expected): WeKnoraClient(self.url,key).knowledge_search(query,["kb"])
    def test_sse_complete(self):
        kb=WeKnoraClient(self.url,"fixture-key")
        self.assertEqual(kb.knowledge_chat("session 1","hello",["kb"]).text,"part two")
        self.assertEqual(Handler.requests[-1][0],"/api/v1/knowledge-chat/session%201")
        self.assertIs(Handler.requests[-1][3]["agent_enabled"],False)
    def test_sse_negative(self):
        kb=WeKnoraClient(self.url,"fixture-key")
        for q in ("truncated","error","output-limit","wrong-content"):
            with self.subTest(query=q),self.assertRaises(ServiceError):
                kb.knowledge_chat("test",q,["kb"])
    def test_structured(self):
        model=OpenAICompatible(self.url+"/v1","fake","fixture")
        self.assertEqual(model.structured_summary("q",[{"id":"doc-1"}]),{"answer":"synthetic","citation_ids":["doc-1"]})
    def test_tool_call_round_trip(self):
        model=OpenAICompatible(self.url+"/v1","fake","fixture")
        result=build_react(ModelToolDecision(model),max_rounds=3).invoke({"messages":[("user","2+3")],"rounds":0})
        self.assertEqual(result["messages"][-1].content,"five")
        self.assertEqual([m.content for m in result["messages"] if isinstance(m,ToolMessage)],["5"])
        sent=Handler.requests[-1][3]["messages"]
        self.assertEqual(sent[-2]["tool_calls"][0]["id"],sent[-1]["tool_call_id"])
        self.assertEqual(json.loads(sent[-2]["tool_calls"][0]["function"]["arguments"]),{"a":2,"b":3})
    def test_reject_unknown_tool(self):
        def bad(*args):
            return {"choices":[{"finish_reason":"tool_calls","message":{"tool_calls":[{"type":"function","id":"unknown","function":{"name":"shell","arguments":"{}"}}]}}]}
        model=OpenAICompatible("http://fixture","fake","fixture",bad)
        with self.assertRaises(ServiceError):
            build_react(ModelToolDecision(model)).invoke({"messages":[("user","2+3")],"rounds":0})
    def test_structured_wrong_citation(self):
        def bad(*args):
            return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"answer":"bad","citation_ids":["not-provided"]})}}]}
        with self.assertRaises(ServiceError):
            OpenAICompatible("http://fixture","fake","fixture",bad).structured_summary("q",[{"id":"doc-1"}])
    def test_live_gate_and_redacted_report(self):
        kb=WeKnoraClient(self.url,"fixture-key")
        model=OpenAICompatible(self.url+"/v1","fake-model-key","fixture")
        report=run_checks(kb,"test",["kb"],"doc-1",model=model,session="fixture-session",compare=True,negative_query="missing")
        self.assertEqual(report["status"],"PASS")
        raw=json.dumps(report)
        for secret in ("fixture-key","fake-model-key","doc-1","synthetic approved policy","fixture-session"):
            self.assertNotIn(secret,raw)
        self.assertEqual(run_checks(kb,"test",["kb"],"wrong")["status"],"FAIL")
        self.assertEqual(run_checks(kb,"test",["kb"],"doc-1")["status"],"PARTIAL")
        from contextlib import redirect_stderr
        import io
        before=len(Handler.requests)
        with redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
            main(["--query","test","--expected-id","doc-1"],{})
        self.assertEqual(len(Handler.requests),before)
    def test_no_redirect_credentials(self):
        before=len(Handler.requests)
        with self.assertRaisesRegex(ServiceError,"HTTP 307"):
            WeKnoraClient(self.url,"fixture-key").knowledge_search("redirect",["kb"])
        self.assertEqual(len(Handler.requests),before+1)
        self.assertNotEqual(Handler.requests[-1][0],"/redirect-target")
    def test_sse_parser_bounds(self):
        complete=[b'data: {"response_type":"answer","content":"x"}\n',b'\n',b'data: {"response_type":"complete","done":true}\n',b'\n']
        self.assertEqual(parse_knowledge_chat(complete).text,"x")
        for kwargs in ({"max_bytes":10},{"max_events":1}):
            with self.assertRaises(StreamProtocolError):
                parse_knowledge_chat(complete,**kwargs)
        with self.assertRaises(StreamProtocolError): parse_knowledge_chat([b'data: incomplete'])
