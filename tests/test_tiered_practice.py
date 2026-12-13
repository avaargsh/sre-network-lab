"""Tiered exercises must keep stable IDs, independent graders and original L1 routes."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
sys.path.insert(0,str(COURSE/"courseware"))
from tiered_exercises import TIERED_EXERCISES
from exercises import EXERCISES

class TieredPracticeTests(unittest.TestCase):
    def test_complete_tiered_contract(self):
        self.assertEqual(len(EXERCISES),24)
        self.assertEqual(set(TIERED_EXERCISES),{(slug,n,level) for slug,n in EXERCISES for level in (2,3)})
        for (course,n,level),exercise in TIERED_EXERCISES.items():
            self.assertIn((course,n),EXERCISES)
            self.assertIn(level,(2,3))
            self.assertEqual(len(exercise["cases"]),5)
            for code,expected in [(exercise["solution"],0),(exercise["starter"],1),(exercise["wrong"],1)]:
                result=subprocess.run([sys.executable,"-S","-c",code+"\n"+exercise["checks"]],capture_output=True,text=True,timeout=5)
                self.assertEqual(result.returncode,expected,result.stdout+result.stderr)
                self.assertIn("通过 5/5" if expected==0 else "FAIL:",result.stdout)

    def test_generated_independent_level_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            manifest=json.loads((out/"practice-manifest.json").read_text())
            rows={r["id"]:r for r in manifest["exercises"]}
            self.assertEqual(manifest["count"],len(EXERCISES)+len(TIERED_EXERCISES))
            self.assertEqual(rows["llm-studio:02:l1"]["href"],"llm-studio-lesson-02.html#practice")
            self.assertEqual(len(rows),72)
            self.assertEqual(sum(r["case_count"] for r in rows.values()),360)
            for slug,n,level in TIERED_EXERCISES:
                topic=f"{slug}:{n:02d}"
                key=f"{topic}:l{level}"
                row=rows[key]
                self.assertEqual(row["level"],level)
                self.assertEqual(row["topic_id"],topic)
                page=(out/row["href"]).read_text()
                self.assertIn(f'data-exercise-id="{key}"',page)
                self.assertEqual(page.count("data-python-run "),1)
                self.assertIn(rows[topic+":l1"]["href"],page)
                self.assertIn(rows[topic+":l"+str(5-level)]["href"],page)
                self.assertNotIn("data-python-solution",page)
                self.assertNotIn("solution",row)

if __name__=="__main__":
    unittest.main()
