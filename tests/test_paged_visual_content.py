"""Canonical Pool parity, block accounting and exact notebook downloads."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/13-vllm-engine.ipynb"
class PagedTests(unittest.TestCase):
    def test_pool_parity(self):
        js="const m=require(process.argv[1]);const out=[];for(let n=2;n<=16;n++)for(const a of [16,17,33,65])for(const r of [0,16,32]){const x=m.pagedLab(n,a,80,1,48,r);out.push(x.frames.map(f=>[f.status,Object.fromEntries(Object.entries(f.held).map(([k,v])=>[k,v.blocks.length])),f.free]));}console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",js,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for n in range(2,17):
    for a in (16,17,33,65):
        for r in (0,16,32):
            pool=Pool(n)
            frames=[]
            def save(status):
                frames.append([status,dict(pool.held),n-sum(pool.held.values())])
            save("initial")
            for k,t in (("a",a),("b",80),("c",1)):
                save("admitted" if pool.admit(k,t+r) else "rejected")
            if "a" in pool.held:
                pool.release("a")
                save("released")
            else:
                save("skipped")
            if "c" in pool.held:
                save("skipped")
            else:
                save("admitted" if pool.admit("c",48+r) else "rejected")
            out.append(frames)
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),180)
        self.assertEqual(actual,expected)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-13.html").read_text()
            self.assertIn('data-core-ai="paged"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
