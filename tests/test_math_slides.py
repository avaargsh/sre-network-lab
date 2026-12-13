"""Offline contracts for Slidev lesson/notebook pairing and derived public assets."""
import pathlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

COURSE = pathlib.Path(__file__).resolve().parents[1] / "courses" / "math-for-programmers"
SLIDES = COURSE / "slides"


class MathSlidesTest(unittest.TestCase):
    def test_each_notebook_has_one_linked_deck_and_teaching_notes(self):
        notebooks = sorted((COURSE / "notebooks").glob("*.ipynb"))
        entry = (SLIDES / "slides.md").read_text()
        self.assertEqual(len(notebooks), 18)
        self.assertEqual(len(list((SLIDES / "lessons").glob("*.md"))), 18)
        for number, nb in enumerate(notebooks, 1):
            with self.subTest(notebook=nb.name):
                deck = (SLIDES / "lessons" / (nb.stem + ".md")).read_text()
                self.assertIn(f"src: ./lessons/{nb.stem}.md", entry)
                self.assertIn(f"src: ./derivations/{number:02}.md", entry)
                self.assertIn(f'<Link to="lesson-{number:02}">', entry)
                self.assertIn(f"routeAlias: lesson-{number:02}", deck)
                self.assertIn(f'href="/notebooks/{nb.name}" download', deck)
                self.assertIn("复述：", deck)
                self.assertGreaterEqual(len(re.findall(r"^# ", deck, re.M)), 4)
                self.assertEqual(len(re.findall(r"^# ", deck, re.M)),
                                 len(re.findall(r"^<!--", deck, re.M)))

    def test_integrated_reading_page_links(self):
        with tempfile.TemporaryDirectory() as temp:
            out = pathlib.Path(temp) / "dist"
            subprocess.run([sys.executable, str(COURSE / "courseware" / "build.py"),
                            "--with-slides", "--output", str(out)], check=True,
                           capture_output=True, text=True, timeout=30)
            self.assertIn('slides/#/contents', (out / "index.html").read_text())
            for n in range(1, 19):
                page = (out / f"lesson-{n:02}.html").read_text()
                self.assertIn(f'slides/#/lesson-{n:02}', page)
                self.assertIn(f'slides/#/presenter/lesson-{n:02}', page)
                self.assertIn(f'slides/#/derive-{n:02}', page)
                self.assertNotIn('id="presentation"', page)

    def test_prepare_uses_exact_notebooks_and_valid_svg(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            slides = root / "slides"
            slides.mkdir()
            shutil.copyfile(SLIDES / "prepare.py", slides / "prepare.py")
            (root / "courseware").mkdir()
            shutil.copyfile(COURSE / "courseware" / "charts.py", root / "courseware" / "charts.py")
            shutil.copyfile(COURSE / "courseware" / "lesson_guides.json", root / "courseware" / "lesson_guides.json")
            shutil.copytree(COURSE / "notebooks", root / "notebooks")
            subprocess.run([sys.executable, str(slides / "prepare.py")], check=True,
                           capture_output=True, text=True, timeout=30)
            guides=json.loads((root / "courseware" / "lesson_guides.json").read_text())
            self.assertEqual(len(list((slides / "derivations").glob("*.md"))),18)
            from html import escape
            for guide in guides:
                n=guide["number"]
                page=(slides / "derivations" / f"{n:02}.md").read_text()
                self.assertIn(f"routeAlias: derive-{n:02}",page)
                self.assertEqual(page.count("<li v-click>"),len(guide["steps"]))
                for step in guide["steps"]:
                    self.assertIn(f"<li v-click>{escape(step)}</li>",page)
            public = slides / "public"
            for nb in (COURSE / "notebooks").glob("*.ipynb"):
                self.assertEqual(nb.read_bytes(), (public / "notebooks" / nb.name).read_bytes())
            referenced = set()
            for deck in (SLIDES / "lessons").glob("*.md"):
                referenced.update(re.findall(r'src="/graphs/([^"]+)"', deck.read_text()))
            self.assertEqual(len(referenced), 13)
            self.assertEqual(referenced, {p.name for p in (public / "graphs").glob("*.svg")})
            for img in public.rglob("*.svg"):
                self.assertEqual(ET.parse(img).getroot().tag, "{http://www.w3.org/2000/svg}svg")


if __name__ == "__main__":
    unittest.main()
