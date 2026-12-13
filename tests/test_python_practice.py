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
        self.assertEqual(set(EXERCISES), {
            ("llm-studio",12), ("ai-infra",7), ("post-training",7),
            ("ai-infra",4), ("ai-infra",6), ("ai-infra",13),
            ("deep-learning",13), ("deep-learning",14), ("llm-studio",2),
            ("llm-studio",5), ("llm-studio",10), ("post-training",3),
            ("post-training",1), ("post-training",4), ("post-training",5),
            ("post-training",6), ("post-training",8), ("post-training",9),
            ("ai-infra",8), ("ai-infra",9), ("ai-infra",10),
            ("ai-infra",11), ("ai-infra",14), ("ai-infra",18),
        })
        guides=json.loads((COURSE/"courseware/core_ai_guides.json").read_text())
        self.assertEqual(set(EXERCISES),{(g["module"],g["number"]) for g in guides})
        self.assertEqual(len(guides),24)
        for (slug,n),e in EXERCISES.items():
            with self.subTest(slug=slug,n=n):
                self.assertIs(e,get_exercise(slug,n))
                self.assertEqual(len(e["cases"]),5)
                for code,expected in [(e["solution"],0),(e["starter"],1),(e["wrong"],1)]:
                    r=subprocess.run([sys.executable,"-S","-c",code+"\n"+e["checks"]],capture_output=True,text=True,timeout=5)
                    self.assertEqual(r.returncode,expected,r.stdout+r.stderr)
                    if expected == 0:
                        self.assertIn("通过 5/5",r.stdout)
                    else:
                        self.assertIn("FAIL:",r.stdout)
                        if code == e["starter"]:
                            self.assertIn("通过 0/5",r.stdout)
        self.assertIsNone(get_exercise("ai-infra",1))
    def test_generated_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            manifest=json.loads((out/"course-manifest.json").read_text())
            runtimes={(m["id"],row["number"]):row["runtime"] for m in manifest["modules"] for row in m["lessons"]}
            self.assertEqual(manifest["local_lessons"],11)
            self.assertEqual(manifest["browser_lessons"],77)
            for (slug,n),e in EXERCISES.items():
                page=(out/f"{slug}-lesson-{n:02d}.html").read_text()
                self.assertEqual(page.count("data-python-run "),1, f"{slug}/{n}")
                if runtimes[(slug,n)]=="local":
                    self.assertIn("本地真实 PyTorch CPU 实验",page)
                    self.assertIn('value="practice" selected',page)
                    self.assertNotIn('value="example"',page)
                    self.assertIn("仅标准库编程自测",page)
                else:
                    self.assertIn('value="example"',page)
                self.assertIn("data-python-mode",page)
                self.assertIn("data-python-checks",page)
                self.assertIn("data-python-starter",page)
                self.assertNotIn("data-python-solution",page)
            self.assertNotIn("data-python-mode",(out/"ai-infra-lesson-01.html").read_text())
if __name__=="__main__":unittest.main()
