import unittest
import json
import subprocess
import tempfile
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'courses/math-for-programmers/courseware'))
from practice_catalog import practice_rows


class PracticeCatalogTests(unittest.TestCase):
    def test_stable_ids_and_runtime_specific_links(self):
        modules = [{"id": "demo", "title": "Demo", "lessons": [
            {"number": 2, "page": "demo-lesson-02.html", "runtime": "local"},
            {"number": 1, "page": "demo-lesson-01.html", "runtime": "browser"},
        ]}]
        exercise = {"title": "Example", "task": "Do it", "cases": [1, 2], "solution": "PRIVATE"}
        rows = practice_rows(modules, {("demo", 2): exercise, ("demo", 1): exercise})
        self.assertEqual([r["id"] for r in rows], ["demo:01:l1", "demo:02:l1"])
        self.assertEqual([r["href"] for r in rows], ["demo-lesson-01.html#practice", "demo-lesson-02.html#coding-practice"])
        self.assertEqual(rows[1]["notebook_runtime"], "local")
        self.assertEqual(rows[0]["level"], 1)
        self.assertEqual(rows[0]["topic_id"], "demo:01")
        self.assertEqual(rows[0]["case_count"], 2)
        self.assertNotIn("solution", rows[0])
        self.assertNotIn("cases", rows[0])

    def test_partial_bundle_and_orphan(self):
        self.assertEqual(practice_rows([], {("demo", 1): {}}), [])
        with self.assertRaises(ValueError):
            practice_rows([{"id": "demo", "title": "Demo", "lessons": []}], {("demo", 1): {}})

    def test_generated_catalog_matches_live_registry(self):
        from exercises import EXERCISES
        from tiered_exercises import TIERED_EXERCISES
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dist"
            subprocess.run([sys.executable, str(root/"courses/math-for-programmers/courseware/build.py"), "--output", str(out)], check=True, timeout=60)
            manifest = json.loads((out/"practice-manifest.json").read_text())
            self.assertEqual(manifest["schema"], 1)
            self.assertEqual(manifest["count"], len(EXERCISES)+len(TIERED_EXERCISES))
            rows = manifest["exercises"]
            self.assertEqual({(r["course"], r["lesson"]) for r in rows if r["level"]==1}, set(EXERCISES))
            self.assertEqual(len({r["id"] for r in rows}), len(rows))
            self.assertIn('href="practice.html"', (out/"learning-path.html").read_text())
            index = (out/"practice.html").read_text()
            for row in rows:
                href, _, anchor = row["href"].partition("#")
                self.assertIn(f'href="{row["href"]}"', index)
                self.assertTrue((out/href).is_file())
                if anchor:
                    self.assertIn(f'id="{anchor}"', (out/href).read_text())
                self.assertNotIn("solution", row)
                self.assertNotIn("checks", row)
                exercise=EXERCISES[(row["course"],row["lesson"])] if row["level"]==1 else TIERED_EXERCISES[(row["course"],row["lesson"],row["level"])]
                self.assertEqual(row["case_count"], len(exercise["cases"]))


if __name__ == "__main__":
    unittest.main()
