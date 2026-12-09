"""Compare ring byte accounting and complete SUM against the canonical Notebook."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/11-collectives.ipynb"

class RingVisualTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let p=2;p<=8;p++)for(let c=128;c<=1024;c+=128){const x=m.ringLab(p,c);out.push([x.sentBytes,x.reduced,x.frames.at(-1).cells.map(r=>r.flatMap(v=>v.values))]);}console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for p in range(2,9):
    vectors=[[(1 if r==0 else r*10)*(i+1) for i in range(2*p)] for r in range(p)]
    reduced=[sum(col) for col in zip(*vectors)]
    for c in range(128,1025,128):
        out.append([ring_sent(p*c,p),reduced,[reduced]*p])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),56)
        self.assertEqual(actual,expected)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-11.html").read_text()
            self.assertIn('data-core-ai="ring"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
