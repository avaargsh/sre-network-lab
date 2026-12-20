"""Agent Engineering extension of the existing static site."""
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/agent-engineering"
BUILDER=ROOT/"courses/math-for-programmers/courseware/build.py"

class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[];self.scripts=[];self.editors=0;self.flow=None;self.body={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="body":self.body=a
        if tag=="a" and a.get("href"):self.links.append(a["href"])
        if tag=="script" and a.get("src"):self.scripts.append(a["src"])
        if tag=="textarea" and "data-python-editor" in a:self.editors+=1
        if "data-agent-flow" in a:self.flow=json.loads(a["data-agent-flow"])

class AgentCoursewareTests(unittest.TestCase):
    def test_integrated_site_and_portable_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(BUILDER),"--output",str(out),"--with-slides"],check=True,timeout=60)
            old=json.loads((out/"course-manifest.json").read_text())
            self.assertEqual((old["lessons"],old["browser_lessons"],old["local_lessons"],len(old["modules"])),(88,77,11,6))
            manifest=json.loads((out/"agent-engineering-manifest.json").read_text())
            self.assertEqual((manifest["lesson_count"],manifest["browser_replays"],manifest["local_runtime_lessons"]),(12,12,12))
            self.assertEqual([r["number"] for r in manifest["lessons"]],list(range(1,13)))
            paths=json.loads((COURSE/"fixtures/incident-replays.json").read_text())["lessons"]
            home=Markup();home.feed((out/"learning-path.html").read_text())
            self.assertIn(manifest["page"],home.links)
            catalog=Markup();catalog.feed((out/manifest["page"]).read_text())
            self.assertEqual(catalog.body["data-course"],"agent-engineering")
            self.assertEqual(catalog.body["data-course-count"],"12")
            for r in manifest["lessons"]:
                n=r["number"]
                with self.subTest(lesson=n):
                    self.assertIn(r["page"],catalog.links)
                    self.assertEqual(r["runtime"],"local-langgraph")
                    parser=Markup();parser.feed((out/r["page"]).read_text())
                    self.assertEqual(parser.editors,0)
                    self.assertIn("agent-flow.js",parser.scripts)
                    self.assertEqual(parser.body["data-course"],"agent-engineering")
                    self.assertEqual(parser.body["data-lesson"],str(n))
                    self.assertEqual(parser.body["data-course-count"],"12")
                    self.assertEqual(parser.flow["observations"],paths[f"{n:02d}"])
                    self.assertIn(r["download"],parser.links)
                    self.assertIn(r["lesson_download"],parser.links)
                    self.assertIn(manifest["bundle"],parser.links)
                    self.assertEqual((out/r["download"]).read_bytes(),(COURSE/"notebooks"/Path(r["download"]).name).read_bytes())
                    self.assertEqual((out/r["lesson_download"]).read_bytes(),(COURSE/"lessons"/Path(r["lesson_download"]).name).read_bytes())
                    # All non-fragment local links point to real files; Agent doesn't claim Slidev.
                    for link in parser.links:
                        if not link.startswith(("#","https://")):
                            self.assertTrue((out/link).is_file(),link)
            archive=out/manifest["bundle"]
            with zipfile.ZipFile(archive) as z:
                names=z.namelist()
                self.assertEqual(z.testzip(),None)
                self.assertEqual(len(names),len(set(names)))
                for name in names:
                    self.assertTrue(name.startswith("agent-engineering/"))
                    self.assertNotIn("..",Path(name).parts)
                    self.assertNotIn("__pycache__",Path(name).parts)
                    self.assertFalse(name.endswith((".sqlite",".env",".log")))
                for path in ("README.md","requirements.lock.txt","requirements.notebook.lock.txt","labs/incidents.py","practice/student.py","scripts/export_incident_replays.py","fixtures/incident-replays.json"):
                    self.assertEqual(z.read(f"agent-engineering/{path}"),(COURSE/path).read_bytes())
                for row in manifest["lessons"]:
                    name=Path(row["download"]).name
                    self.assertEqual(z.read(f"agent-engineering/notebooks/{name}"),(COURSE/"notebooks"/name).read_bytes())

if __name__=="__main__":unittest.main()
