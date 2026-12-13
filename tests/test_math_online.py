"""Generated source, Python core and portable bundle contracts."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile
from html.parser import HTMLParser

ROOT=pathlib.Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
sys.path.insert(0,str(COURSE/"courseware"))
from online import core_source, PLOTS

class Editor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active=False
        self.source=""
    def handle_starttag(self,tag,attrs):
        if tag=="textarea" and "data-python-editor" in dict(attrs): self.active=True
    def handle_endtag(self,tag):
        if tag=="textarea": self.active=False
    def handle_data(self,data):
        if self.active:self.source+=data

class OnlineTests(unittest.TestCase):
    def test_course_build_and_independent_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=pathlib.Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            with zipfile.ZipFile(out/"math-studio-local.zip") as archive:
                entries=set(archive.namelist())
                self.assertIn("math-for-programmers/START-HERE.md",entries)
                self.assertIn("math-for-programmers/slides/package-lock.json",entries)
                self.assertIn("math-for-programmers/courseware/_headers",entries)
                self.assertFalse(any("node_modules/" in p or "/dist/" in p or "/.git/" in p for p in entries))
                for path in (COURSE/"notebooks").glob("*.ipynb"):
                    self.assertEqual(archive.read("math-for-programmers/notebooks/"+path.name),path.read_bytes())
            for path in sorted((COURSE/"notebooks").glob("*.ipynb")):
                n=int(path.name[:2])
                with self.subTest(lesson=n):
                    notebook=json.loads(path.read_text())
                    lesson={"number":n,"cells":notebook["cells"]}
                    source=core_source(lesson)
                    parser=Editor();parser.feed((out/f"lesson-{n:02d}.html").read_text())
                    self.assertEqual(parser.source,source)
                    self.assertNotIn("import matplotlib",source)
                    helper="import math\ndef show_plot(xs,ys,title):\n    assert len(xs)==len(ys) and 2<=len(xs)<=1000\n    assert all(math.isfinite(v) for v in [*xs,*ys])\n    print('PLOT PASS')\n"
                    result=subprocess.run([sys.executable,"-S","-c",helper+source],capture_output=True,text=True,timeout=30)
                    self.assertEqual(result.returncode,0,result.stderr)
                    self.assertIn(f"MATH-STUDIO-{n:02d} PASS",result.stdout)
                    self.assertEqual("PLOT PASS" in result.stdout,n in PLOTS)
            for name in ("online.js","runner-frame.html","runner-frame.js","python-worker.js","_headers"):
                self.assertTrue((out/name).is_file())

if __name__=="__main__": unittest.main()
