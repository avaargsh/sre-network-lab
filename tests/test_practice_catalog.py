import unittest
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


if __name__ == "__main__":
    unittest.main()
