"""Check generated content and independent Python/JS numerical parity."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
CASES=[("deep-learning","13-attention",13,"attention"),("deep-learning","14-transformer",14,"transformer"),("post-training","09-grpo-objective",9,"grpo")]

class CoreAITests(unittest.TestCase):
    def test_generated_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            self.assertTrue((out/"core-ai.js").is_file())
            for module,slug,n,kind in CASES:
                page=(out/f"{module}-lesson-{n:02d}.html").read_text()
                self.assertIn(f'data-core-ai="{kind}"',page)
                self.assertEqual(page.count("data-derivation"),1)
                self.assertEqual(page.count("data-quiz "),2)
                self.assertIn("手算",page)
                self.assertIn("适用边界",page)
    def test_parity(self):
        js=COURSE/"courseware/core-ai.js"
        script="const m=require(process.argv[1]);console.log(JSON.stringify([m.attention(0,true),m.transformer(1),m.grpo(1,0,1,0)]))"
        observed=json.loads(subprocess.check_output(["node","-e",script,str(js)],text=True))
        expected=["[out, weights]","out","a"]
        for case,actual,expr in zip(CASES,observed,expected):
            module,slug,n,kind=case
            nb=json.loads((ROOT/"courses"/module/"notebooks"/(slug+".ipynb")).read_text())
            source="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
            # Canonical notebook baseline, not a duplicate Python implementation.
            result=subprocess.check_output([sys.executable,"-S","-c",source+"\nimport json\nprint(json.dumps("+expr+"))"],text=True)
            want=json.loads(result.splitlines()[-1])
            got=[actual["output"],actual["weights"]] if kind=="attention" else actual["output"] if kind=="transformer" else actual["advantages"]
            def compare(x,y):
                if isinstance(x,list):
                    self.assertEqual(len(x),len(y))
                    for a,b in zip(x,y): compare(a,b)
                else: self.assertAlmostEqual(x,y,places=9)
            compare(got,want)
if __name__=="__main__": unittest.main()
