"""Capstone catalog must reuse canonical lessons and explicit downloadable assets."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
sys.path.insert(0,str(COURSE/"courseware"))
from capstone_catalog import project_rows

class CapstoneCatalogTests(unittest.TestCase):
    def test_math_only_bundle(self):
        modules=[{"id":"math-for-programmers","title":"Math Studio","lessons":[{"number":18,"page":"lesson-18.html","download":"notebooks/18-machine-learning.ipynb","runtime":"browser"}]}]
        rows=project_rows(modules)
        self.assertEqual([r["id"] for r in rows],["math-for-programmers"])
        self.assertEqual(rows[0]["assets"][0]["href"],"projects.html")

    def test_full_generated_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            data=json.loads((out/"capstone-manifest.json").read_text())
            self.assertEqual(data["schema"],1)
            self.assertEqual(data["count"],6)
            rows={r["id"]:r for r in data["projects"]}
            manifest=json.loads((out/"course-manifest.json").read_text())
            self.assertEqual(set(rows),{m["id"] for m in manifest["modules"]})
            html=(out/"capstones.html").read_text()
            for slug,row in rows.items():
                self.assertTrue(row["deliverables"])
                self.assertTrue(row["acceptance"])
                self.assertTrue(row["boundary"])
                self.assertEqual(len(row["milestones"]),3)
                self.assertEqual([m["id"] for m in row["milestones"]],["plan","execute","verify"])
                report=out/row["report_template"]
                self.assertTrue(report.is_file())
                template=report.read_text()
                self.assertIn(row["title"],template)
                self.assertIn(row["boundary"],template)
                for milestone in row["milestones"]:
                    self.assertIn(milestone["task"],template)
                    self.assertIn(milestone["evidence"],template)
                self.assertIn("NOT_RUN",template)
                self.assertIn(f'href="{row["report_template"]}"',html)
                self.assertIn("60 秒口述",template)
                self.assertIn(f'data-capstone-id="{slug}"',html)
                self.assertEqual(len({m["task"] for m in row["milestones"]}),3)
                for asset in row["assets"]:
                    self.assertTrue((out/asset["href"]).is_file(),asset)
                    self.assertIn(f'href="{asset["href"]}"',html)
            for name in ("README.md","starter.py","reference.py"):
                self.assertEqual((out/"capstone-assets/ai-foundations/regression"/name).read_bytes(),(ROOT/"courses/ai-foundations/projects/regression"/name).read_bytes())
            self.assertEqual(rows["deep-learning"]["runtime"],"local")
            self.assertEqual(rows["llm-studio"]["runtime"],"local")
            self.assertIn('href="capstones.html"',(out/"learning-path.html").read_text())
            self.assertIn('href="projects.html"',html)
            self.assertTrue((out/"projects.html").is_file())

if __name__=="__main__":
    unittest.main()
