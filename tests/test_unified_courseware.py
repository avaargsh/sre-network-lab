"""Unified site: canonical notebooks, dependency gate, portable downloads."""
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
from exercises import get_exercise
MODULES={"ai-foundations":(11,11),"deep-learning":(16,14),"llm-studio":(13,9),"post-training":(12,7),"ai-infra":(18,18)}

class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active=False
        self.editors=0
        self.source=""
        self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="textarea" and "data-python-editor" in a:
            self.active=True;self.editors+=1
        if tag=="a" and a.get("href"): self.links.append(a["href"])
    def handle_endtag(self,tag):
        if tag=="textarea": self.active=False
    def handle_data(self,text):
        if self.active: self.source+=text

class UnifiedTests(unittest.TestCase):
    def test_all_course_pages_and_runtime_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            manifest=json.loads((out/"course-manifest.json").read_text())
            self.assertEqual(manifest["lessons"],88)
            self.assertEqual(manifest["browser_lessons"],77)
            self.assertEqual(manifest["local_lessons"],11)
            for module,(count,online) in MODULES.items():
                rows=next(m["lessons"] for m in manifest["modules"] if m["id"]==module)
                self.assertEqual(len(rows),count)
                self.assertEqual(sum(r["runtime"]=="browser" for r in rows),online)
                self.assertTrue((out/f"course-{module}.html").is_file())
                for r in rows:
                    with self.subTest(module=module,lesson=r["number"]):
                        path=ROOT/"courses"/module/"notebooks"/r["notebook"]
                        nb=json.loads(path.read_text())
                        self.assertEqual((out/r["download"]).read_bytes(),path.read_bytes())
                        parser=Markup();parser.feed((out/r["page"]).read_text())
                        self.assertIn(r["download"],parser.links)
                        expected="\n\n".join("".join(c["source"]).rstrip() for c in nb["cells"] if c["cell_type"]=="code")+"\n"
                        if r["runtime"]=="browser":
                            self.assertEqual(parser.editors,1)
                            self.assertEqual(parser.source,expected)
                            result=subprocess.run([sys.executable,"-S","-c",expected],capture_output=True,text=True,timeout=30)
                            self.assertEqual(result.returncode,0,result.stderr)
                        else:
                            exercise=get_exercise(module,r["number"])
                            self.assertEqual(parser.editors,1 if exercise else 0)
                            if exercise:
                                self.assertEqual(parser.source,exercise["starter"])
                            self.assertIn("PyTorch", (out/r["page"]).read_text())
            self.assertEqual(len(list(out.glob("lesson-*.html"))),18)
            self.assertEqual(len(list((out/"notebooks").glob("*.ipynb"))),18)
            for m in manifest["modules"]:
                self.assertTrue((out/m["page"]).is_file())

if __name__=="__main__": unittest.main()
