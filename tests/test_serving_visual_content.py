"""Compare JS serving model to independent notebook timestamps and preserve release gate."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/18-serving-capstone.ipynb"
class ServingTests(unittest.TestCase):
    def test_parity(self):
        js="const m=require(process.argv[1]);const out=[];for(let p=2;p<=12;p++)for(let s=1;s<=4;s++)for(const cache of [false,true])for(const same of [false,true])out.push(m.servingLab(p,s,cache,same));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",js,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
assert gate(ok,"candidate-1")=="PASS"
assert gate(ok|{"ttft_p95_ms":float("nan")},"candidate-1")=="HOLD"
print(json.dumps([serving_reference(p,s,c,k) for p in range(2,13) for s in range(1,5) for c in (False,True) for k in (False,True)]))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),176)
        self.assertEqual(actual,expected)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-18.html").read_text()
            self.assertIn('data-core-ai="serving"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
