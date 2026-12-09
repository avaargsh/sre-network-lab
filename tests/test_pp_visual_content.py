"""Compare every supported pipeline setting against the original timeline()."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/09-pipeline-parallel.ipynb"

class PPVisualTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let p=1;p<=8;p++)for(let b=1;b<=32;b++)out.push(m.ppLab(p,b));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for p in range(1,9):
    for m in range(1,33):
        a=timeline(p,m)
        busy=sum(v is not None for row in a for v in row)
        slots=sum(map(len,a))
        out.append([a,busy,slots,slots-busy,busy/slots])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),256)
        for m,(a,busy,slots,idle,u) in zip(actual,expected):
            self.assertEqual(m["frames"],a)
            self.assertEqual([m["busy"],m["slots"],m["idle"]],[busy,slots,idle])
            self.assertAlmostEqual(m["utilization"],u,places=12)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-09.html").read_text()
            self.assertIn('data-core-ai="pp"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
