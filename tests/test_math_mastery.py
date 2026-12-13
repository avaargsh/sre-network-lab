"""Verify the authored teaching layer, downloadable guides, project artifacts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
class MasteryTests(unittest.TestCase):
    def test_content_and_projects(self):
        data=json.loads((COURSE/"courseware/lesson_mastery.json").read_text())
        self.assertEqual([g["number"] for g in data],list(range(1,19)))
        self.assertEqual(sum(len(g["practice"]) for g in data),54)
        for g in data:
            self.assertEqual([p["level"][:2] for p in g["practice"]],["L1","L2","L3"])
            self.assertTrue(all(p["answer"] and p["question"] for p in g["practice"]))
            for key in ("worked","misconception","correction","application","boundary"):
                self.assertTrue(g[key])
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for g in data:
                n=g["number"]
                page=(out/f"lesson-{n:02d}.html").read_text()
                self.assertEqual(page.count("data-mastery-exercise"),3)
                self.assertIn("data-worked-example",page)
                self.assertIn("data-misconception",page)
                self.assertIn("分层练习与讲评",(out/"guides"/f"lesson-{n:02d}.md").read_text())
            for n in range(1,4):
                path=COURSE/"projects"/f"project-{n}.py"
                nb=json.loads((COURSE/"projects"/f"project-{n}.ipynb").read_text())
                code="".join(next(c for c in nb["cells"] if c["cell_type"]=="code")["source"])
                self.assertTrue(path.read_text().endswith(code))
                self.assertEqual((out/"projects"/path.name).read_bytes(),path.read_bytes())
                result=subprocess.run([sys.executable,"-S",str(path)],capture_output=True,text=True,timeout=30)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertIn(f"MATH-PROJECT-{n} PASS",result.stdout)
if __name__=="__main__":unittest.main()
