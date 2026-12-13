"""Independent DPO math and canonical PPO Notebook parity; preserve runtime boundaries."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
POST=ROOT/"courses/post-training/notebooks"

class PreferenceTests(unittest.TestCase):
    def test_math_reference(self):
        script="const m=require(process.argv[1]);console.log(JSON.stringify([[-2,.4],[0,.4],[2,.4],[2,0]].map(v=>m.dpo(...v)).concat([[1.5,2,.2,.9,.8],[.5,-2,.2,.9,.8],[.5,2,.1,.9,0],[1.5,-2,.1,0,1]].map(v=>m.ppo(...v)))))"
        models=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        ref=[.3,-.4,.1]
        refprob=math.exp(ref[1])/sum(map(math.exp,ref))
        for m,(shift,beta) in zip(models[:4],[(-2,.4),(0,.4),(2,.4),(2,0)]):
            logits=[.3-shift,-.4+shift,.1]
            p=[math.exp(x)/sum(map(math.exp,logits)) for x in logits]
            self.assertAlmostEqual(m["referenceChosen"],refprob,places=12)
            self.assertAlmostEqual(m["chosen"],p[1],places=12)
            self.assertAlmostEqual(m["margin"],2*shift,places=12)
            self.assertAlmostEqual(m["loss"],math.log1p(math.exp(-beta*2*shift)),places=12)
        nb=json.loads((POST/"08-ppo-gae.ipynb").read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="\nimport json\nprint(json.dumps([[surrogate(r,a,e),gae([0,1],[.2,.4,0],g,l)] for r,a,e,g,l in [(1.5,2,.2,.9,.8),(.5,-2,.2,.9,.8),(.5,2,.1,.9,0),(1.5,-2,.1,0,1)]]))"
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+extra],text=True).splitlines()[-1])
        for m,(objective,advantages) in zip(models[4:],expected):
            self.assertAlmostEqual(m["objective"],objective,places=12)
            self.assertAlmostEqual(m["actorLoss"],-objective,places=12)
            for x,y in zip(m["gae"],advantages):
                self.assertAlmostEqual(x,y,places=12)
    def test_generated_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for n,kind,name,online in [(6,"dpo","06-dpo.ipynb",False),(8,"ppo","08-ppo-gae.ipynb",True)]:
                html=(out/f"post-training-lesson-{n:02d}.html").read_text()
                self.assertIn(f'data-core-ai="{kind}"',html)
                self.assertEqual(html.count("data-derivation"),1)
                self.assertEqual(html.count("data-quiz "),2)
                self.assertEqual(html.count("data-python-run "),1)
                if online:
                    self.assertIn('value="example"',html)
                else:
                    self.assertIn("本地真实 PyTorch CPU",html)
                    self.assertIn('value="practice" selected',html)
                    self.assertNotIn('value="example"',html)
                self.assertEqual((out/"course-notebooks/post-training"/name).read_bytes(),(POST/name).read_bytes())
if __name__=="__main__":unittest.main()
