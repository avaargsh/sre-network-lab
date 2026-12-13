"""Check generated teaching pages and independently evaluate the toy mathematics."""
import json
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"

class KVLoRATests(unittest.TestCase):
    def test_math_reference(self):
        script="""const m=require(process.argv[1]);console.log(JSON.stringify([m.kvCache(7,3,4,4),m.lora(1,3,.5),m.lora(2,4,1)]))"""
        cache,*models=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        # Original Notebook dimensions: 2 layers, batch 2, heads 4, T=7, width 8, FP32.
        self.assertEqual(cache["bytes"],2*2*2*7*4*8*4)
        self.assertEqual(cache["mask"],[[int(j<=i) for j in range(7)] for i in range(4,7)])
        self.assertEqual(cache["visibleScores"],sum(range(5,8)))
        for model,(r,alpha,strength) in zip(models,[(1,3,Fraction(1,2)),(2,4,Fraction(1))]):
            a=[[1,2],[3,4]][:r]
            b=[[strength,0],[0,strength]]
            delta=[[sum(b[i][k]*a[k][j] for k in range(r))*Fraction(alpha,r) for j in range(2)] for i in range(2)]
            merged=[[int(i==j)+delta[i][j] for j in range(2)] for i in range(2)]
            self.assertEqual(model["trainable"],r*(12+10))
            self.assertEqual(model["delta"],delta)
            self.assertEqual(model["merged"],merged)
            self.assertEqual(model["adapterOutput"],[row[0]+2*row[1] for row in merged])
            self.assertEqual(model["adapterOutput"],model["mergedOutput"])

    def test_pages_keep_local_torch_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for page,kind,notebook in [
                ("llm-studio-lesson-10.html","kv-cache","llm-studio/notebooks/10-kv-cache.ipynb"),
                ("post-training-lesson-03.html","lora","post-training/notebooks/03-lora.ipynb")
            ]:
                html=(out/page).read_text()
                self.assertIn(f'data-core-ai="{kind}"',html)
                self.assertEqual(html.count("data-derivation"),1)
                self.assertEqual(html.count("data-quiz "),2)
                self.assertIn("本地真实 PyTorch CPU",html)
                self.assertEqual(html.count("data-python-run "),1)
                self.assertIn('value="practice" selected',html)
                self.assertNotIn('value="example"',html)
                module,_,name=notebook.split("/")
                self.assertEqual((out/"course-notebooks"/module/name).read_bytes(),(ROOT/"courses"/notebook).read_bytes())
if __name__=="__main__":unittest.main()
