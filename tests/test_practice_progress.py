import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"

class PracticeProgressTests(unittest.TestCase):
    def test_generated_identity_and_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run(["python3",str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            rows=json.loads((out/"practice-manifest.json").read_text())["exercises"]
            self.assertEqual(len(rows),72)
            for row in rows:
                page=(out/row["href"].split("#")[0]).read_text()
                self.assertIn(f'data-practice-id="{row["id"]}"',page)
                self.assertIn('src="practice-progress.js"',page)
                self.assertIn("data-practice-record",page)
            self.assertNotIn("data-practice-id=", (out/"lesson-01.html").read_text())
            self.assertTrue((out/"practice-progress.js").is_file())

    @unittest.skipUnless(shutil.which("node"),"Node required for progress state test")
    def test_state_machine(self):
        result=subprocess.run(["node",str(COURSE/"courseware/test_practice_progress.cjs")],capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

if __name__=="__main__":
    unittest.main()
