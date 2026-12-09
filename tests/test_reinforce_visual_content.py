"""Independent two-action distribution reference and original Notebook parity."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/post-training/notebooks/07-policy-gradient.ipynb"
class ReinforceVisualTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let i=-30;i<=30;i++)for(let j=-5;j<=15;j++)out.push(m.reinforceLab(i/10,j/10));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        self.assertEqual(len(actual),1281)
        for i in range(-30,31):
            p=1/(1+math.exp(-i/10))
            for j in range(-5,16):
                b=j/10
                g=[(a-b)*(a-p) for a in (0,1)]
                probs=[1-p,p]
                mean=sum(q*x for q,x in zip(probs,g))
                var=sum(q*(x-mean)**2 for q,x in zip(probs,g))
                m=actual[(i+30)*21+j+5]
                self.assertAlmostEqual(m["expected"],mean,places=12)
                self.assertAlmostEqual(m["variance"],var,places=12)
                self.assertAlmostEqual(m["exact"],p*(1-p),places=12)
        nb=json.loads(NB.read_text())
        source="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",source+"\nimport json\nprint(json.dumps([p,exact,expectation(0),baseline]))"],text=True).splitlines()[-1])
        m=actual[(7+30)*21+5]
        for k,v in zip(("p","exact","expected","optimal"),expected):
            self.assertAlmostEqual(m[k],v,places=12)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"post-training-lesson-07.html").read_text()
            self.assertIn('data-core-ai="reinforce"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/post-training"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
