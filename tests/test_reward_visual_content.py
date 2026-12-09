"""Compare manual rewards with the original Notebook features and independent math."""
import ast
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/post-training/notebooks/05-reward-model.ipynb"

class RewardTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let q=-2;q<=4;q++)for(let l=-2;l<=2;l++)for(let b=-5;b<=5;b++)out.push(m.rewardLab(q,l,b));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        data={}
        names={"chosen","rejected","held_chosen","held_rejected"}
        for node in ast.parse(src).body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in names:
                data[node.targets[0].id]=ast.literal_eval(node.value.args[0])
        self.assertEqual(set(data),names)
        self.assertEqual(len(actual),385)
        for m in actual:
            q,l,b=m["quality"],m["length"],m["bias"]
            for key,a,z in [("train","chosen","rejected"),("held","held_chosen","held_rejected")]:
                pairs=m[key]["pairs"]
                self.assertEqual(len(pairs),len(data[a]))
                losses=[];correct=ties=0
                for p,x,y in zip(pairs,data[a],data[z]):
                    plus=q*x[0]+l*x[1]+b
                    minus=q*y[0]+l*y[1]+b
                    delta=plus-minus
                    prob=math.exp(plus)/(math.exp(plus)+math.exp(minus))
                    loss=-math.log(prob)
                    self.assertEqual([p["a"],p["b"],p["plus"],p["minus"],p["delta"]],[x,y,plus,minus,delta])
                    self.assertAlmostEqual(p["prob"],prob,places=12)
                    self.assertAlmostEqual(p["loss"],loss,places=12)
                    losses.append(loss);correct+=delta>0;ties+=delta==0
                self.assertEqual([m[key]["correct"],m[key]["ties"]],[correct,ties])
                self.assertAlmostEqual(m[key]["loss"],sum(losses)/len(losses),places=12)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"post-training-lesson-05.html").read_text()
            self.assertIn('data-core-ai="reward"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertEqual(page.count("data-python-run "),1)
            self.assertIn("本地真实 PyTorch CPU",page)
            self.assertIn('value="practice" selected',page)
            self.assertNotIn('value="example"',page)
            self.assertEqual((out/"course-notebooks/post-training"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
