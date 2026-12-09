"""Shared Core AI guide data must drive real Slidev teaching routes."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from html import escape
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
sys.path.insert(0,str(COURSE/"slides"))
from build_decks import prepare_entry,SPECS

class CoreAIDecksTests(unittest.TestCase):
    def test_guide_routes_and_reading_links(self):
        guides=json.loads((COURSE/"courseware/core_ai_guides.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--with-slides","--output",str(out)],check=True,timeout=60)
            manifest=json.loads((out/"course-manifest.json").read_text())
            for slug in SPECS:
                module=next(m for m in manifest["modules"] if m["id"]==slug)
                source=(ROOT/"courses"/slug/"slides/slides.md").read_text()
                entry,headings=prepare_entry(slug,source,module["lessons"])
                selected=[g for g in guides if g["module"]==slug]
                self.assertEqual(len(headings),SPECS[slug])
                self.assertEqual(entry.count("data-core-ai-derivation="),len(selected))
                self.assertEqual(entry.count("data-core-ai-worked="),len(selected))
                for g in selected:
                    n=g["number"]
                    tag=f"{n:02d}"
                    lesson=next(row for row in module["lessons"] if row["number"]==n)
                    self.assertIn(f"routeAlias: derive-{tag}\n",entry)
                    self.assertIn(f"routeAlias: worked-{tag}\n",entry)
                    self.assertEqual(entry.count(f'<Link to="derive-{tag}">逐步推导</Link>'),1)
                    for step in g["steps"]:
                        self.assertIn(f'<li v-click>{escape(step)}</li>',entry)
                    self.assertIn(escape(g["worked"]),entry)
                    self.assertIn(escape(g["post"]["explanation"]),entry)
                    reading=(out/lesson["page"]).read_text()
                    self.assertIn(f"decks/{slug}/#/derive-{tag}",reading)
                    self.assertIn(f"decks/{slug}/#/presenter/derive-{tag}",reading)
                    self.assertIn(f"decks/{slug}/#/worked-{tag}",reading)
                self.assertEqual(source,(ROOT/"courses"/slug/"slides/slides.md").read_text())
            self.assertEqual(len({(g["module"],g["number"]) for g in guides}),len(guides))
    def test_plain_build_no_derivation_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for g in json.loads((COURSE/"courseware/core_ai_guides.json").read_text()):
                text=(out/f'{g["module"]}-lesson-{g["number"]:02d}.html').read_text()
                self.assertNotIn("/#/derive-",text)
                self.assertNotIn("/#/worked-",text)
if __name__=="__main__":unittest.main()
