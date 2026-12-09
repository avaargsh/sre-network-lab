"""Pilot coding exercises must test actual learner functions, not printed claims."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
sys.path.insert(0,str(COURSE/"courseware"))
from exercises import get_exercise,EXERCISES

class ExerciseTests(unittest.TestCase):
    def test_solutions_and_incomplete_starters(self):
        self.assertEqual(len(EXERCISES),3)
        for (slug,n),e in EXERCISES.items():
            with self.subTest(slug=slug,n=n):
                self.assertIs(e,get_exercise(slug,n))
                self.assertGreaterEqual(len(e["cases"]),3)
                for code,expected in [(e["solution"],0),(e["starter"],1),(e["wrong"],1)]:
                    r=subprocess.run([sys.executable,"-S","-c",code+"\n"+e["checks"]],capture_output=True,text=True,timeout=5)
                    self.assertEqual(r.returncode,expected,r.stdout+r.stderr)
        self.assertIsNone(get_exercise("ai-infra",1))
    def test_generated_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for (slug,n),e in EXERCISES.items():
                page=(out/f"{slug}-lesson-{n:02d}.html").read_text()
                self.assertEqual(page.count("data-python-run "),1)
                self.assertIn("data-python-mode",page)
                self.assertIn("data-python-checks",page)
                self.assertIn("data-python-starter",page)
                self.assertNotIn("data-python-solution",page)
            self.assertNotIn("data-python-mode",(out/"ai-infra-lesson-01.html").read_text())
if __name__=="__main__":unittest.main()
