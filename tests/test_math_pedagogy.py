"""Generated teaching UI contract; no external services."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"

class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.attrs=[]
    def handle_starttag(self,tag,attrs):
        self.attrs.append((tag,dict(attrs)))

class PedagogyTests(unittest.TestCase):
    def test_all_lesson_guides_and_build(self):
        guides=json.loads((COURSE/"courseware/lesson_guides.json").read_text())
        self.assertEqual([g["number"] for g in guides],list(range(1,19)))
        for g in guides:
            self.assertEqual(len(g["diagram"]),3)
            self.assertGreaterEqual(len(g["steps"]),4)
            self.assertTrue(g["narration"] and g["solution"])
            for q in (g["pre"],g["post"]):
                self.assertIn(q["correct"],range(len(q["options"])))
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            self.assertTrue((out/"pedagogy.js").is_file())
            self.assertTrue((out/"learning-path.html").is_file())
            self.assertTrue((out/"projects.html").is_file())
            for g in guides:
                i=g["number"]
                page=(out/f"lesson-{i:02d}.html").read_text()
                p=Markup();p.feed(page)
                self.assertEqual(sum("data-derivation" in a for _,a in p.attrs),1)
                self.assertEqual(sum("data-derive-step" in a for _,a in p.attrs),len(g["steps"]))
                self.assertEqual(sum("data-quiz" in a for _,a in p.attrs),2)
                self.assertEqual(sum("data-concept-map" in a for _,a in p.attrs),1)
                self.assertEqual(sum("data-math-lab" in a for _,a in p.attrs),int(g["lab"] is not None))
                self.assertTrue((out/"guides"/f"lesson-{i:02d}.md").is_file())
                self.assertIn("参考答案",page)
                self.assertIn("观察图像 · 建立直觉",page)
                self.assertTrue(any(tag=="svg" and "role" in a for tag,a in p.attrs))

if __name__=="__main__": unittest.main()
