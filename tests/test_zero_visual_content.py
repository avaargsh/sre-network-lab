"""Canonical ZeRO Notebook budget parity and source preservation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/10-zero-fsdp.ipynb"
class ZeroTests(unittest.TestCase):
    def test_parity(self):
        js="const m=require(process.argv[1]);let out=[];for(let n=1;n<=16;n++)for(const d of [1,2,4,8,16])out.push(m.zeroLab(n,d,1,4,0,24).stages.map(s=>s.persistent));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",js,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="\nimport json\nprint(json.dumps([[budget(n*10**9,d,s) for s in range(4)] for n in range(1,17) for d in [1,2,4,8,16]]))"
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),80)
        self.assertEqual(actual,expected)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-10.html").read_text()
            self.assertIn('data-core-ai="zero"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
