"""Static contracts for all five additional decks; original slide sources stay canonical."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
sys.path.insert(0,str(COURSE/"slides"))
from build_decks import prepare_entry, SPECS

class UnifiedDeckTests(unittest.TestCase):
    def test_prepared_entries_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--with-slides","--output",str(out)],check=True,timeout=60)
            manifest=json.loads((out/"course-manifest.json").read_text())
            self.assertEqual(len(manifest["modules"]),6)
            for slug,count in SPECS.items():
                module=next(m for m in manifest["modules"] if m["id"]==slug)
                source=(ROOT/"courses"/slug/"slides/slides.md").read_text()
                generated,headings=prepare_entry(slug,source,module["lessons"])
                self.assertEqual(len(headings),count)
                self.assertEqual(generated.count("routerMode: hash"),1)
                self.assertEqual(generated.count("wakeLock: false"),1)
                self.assertEqual(generated.count("routeAlias: contents"),1)
                self.assertIn(f'href="/course-{slug}.html"',generated)
                self.assertEqual(module["deck"],f"decks/{slug}/#/contents")
                self.assertIn(module["deck"],(out/module["page"]).read_text())
                for row in module["lessons"]:
                    n=row["number"]
                    self.assertIn(f'routeAlias: lesson-{n:02d}',generated)
                    self.assertIn(f'href="/{row["download"]}" download',generated)
                    self.assertIn(f'href="/{row["page"]}#practice"',generated)
                    self.assertIn(f'decks/{slug}/#/lesson-{n:02d}',(out/row["page"]).read_text())
                    self.assertIn(f'decks/{slug}/#/presenter/lesson-{n:02d}',(out/row["page"]).read_text())
                self.assertEqual((ROOT/"courses"/slug/"slides/slides.md").read_text(),source)
            self.assertIn("slides/#/contents",(out/"index.html").read_text())
    def test_plain_build_does_not_advertise_missing_decks(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            manifest=json.loads((out/"course-manifest.json").read_text())
            for m in manifest["modules"]:
                self.assertNotIn("deck",m)
                if m["id"]!="math-for-programmers":
                    self.assertNotIn("decks/",(out/m["page"]).read_text())

if __name__=="__main__": unittest.main()
