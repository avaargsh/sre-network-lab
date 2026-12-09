"""Compare the JavaScript scheduler to the canonical Python Notebook over all supported inputs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/llm-studio/notebooks/12-serving-scheduler.ipynb"
class BatchingTests(unittest.TestCase):
    def test_parity(self):
        js="const m=require(process.argv[1]);const out=[];for(let s=1;s<=4;s++)for(let p=1;p<=8;p++)for(let g=1;g<=10;g++){const x=m.batchingLab(s,p,g);out.push([x.static,x.continuous].map(y=>[Object.fromEntries(Object.entries(y.metrics).map(([k,v])=>[k,[v.ttft,v.e2e,v.tpot]])),y.makespan]));}console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",js,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for s in range(1,5):
    for p in range(1,9):
        for g in range(1,11):
            trace=[("A",0,p,g),("B",0,1,1),("C",1,1,2),("D",2,1,1)]
            out.append([schedule(trace,s,continuous) for continuous in (False,True)])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),320)
        self.assertEqual(actual,expected)
    def test_generated_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"llm-studio-lesson-12.html").read_text()
            self.assertIn('data-core-ai="batching"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/llm-studio"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
