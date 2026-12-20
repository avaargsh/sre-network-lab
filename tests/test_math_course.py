"""Offline tests for notebook and static courseware; no Kubernetes or network."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "courses" / "math-for-programmers"
NOTEBOOKS = sorted((COURSE/"notebooks").glob("*.ipynb"))


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.hashes = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href","src"):
            link = a.get(key)
            if link and not link.startswith(("http://","https://")):
                if link.startswith("#"):
                    self.hashes.append(link[1:])
                else:
                    self.links.append(link)


def local_target_exists(root, href):
    filename, _, fragment = href.partition("#")
    target = root / filename.lstrip("/")
    if not target.is_file():
        return False
    if not fragment:
        return True
    if target.suffix != ".html":
        return False
    parser = LocalLinks()
    parser.feed(target.read_text(encoding="utf-8"))
    return fragment in parser.ids


class MathCourseTest(unittest.TestCase):
    def test_notebook_structure(self):
        self.assertEqual(len(NOTEBOOKS),18)
        for i,path in enumerate(NOTEBOOKS,1):
            with self.subTest(path=path.name):
                nb=json.loads(path.read_text())
                info=nb["metadata"]["course"]
                self.assertEqual(nb["nbformat"],4)
                self.assertGreaterEqual(nb["nbformat_minor"],5)
                self.assertEqual(info["number"],i)
                self.assertEqual(len(set(c["id"] for c in nb["cells"])),len(nb["cells"]))
                self.assertEqual(nb["metadata"]["kernelspec"]["name"],"python3")
                self.assertTrue(any(c["cell_type"]=="code" for c in nb["cells"]))
                self.assertTrue(all(c["cell_type"] in ("code","markdown") for c in nb["cells"]))
                for cell in nb["cells"]:
                    if cell["cell_type"]=="code":
                        self.assertIsNone(cell["execution_count"])
                        self.assertEqual(cell["outputs"],[])
                        self.assertNotIn("from math_for_programmers import","".join(cell["source"]))

    def test_notebooks_run_independently_on_standard_library(self):
        expected = {1:"14",2:"0.30000000000000004",3:"1.414213",8:"6.000",
                    11:"[4, 10]",13:"0.161016",16:"频率 bin 3 幅值 1.0",
                    17:"-3.010",18:"推理 x=5: 11.0"}
        for i,path in enumerate(NOTEBOOKS,1):
            with self.subTest(path=path.name):
                nb=json.loads(path.read_text())
                code="\n\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
                # -S proves the core lesson doesn't need third-party packages.
                result=subprocess.run([sys.executable,"-S","-c",code],capture_output=True,text=True,timeout=30)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertTrue(result.stdout.strip())
                self.assertIn(f"MATH-STUDIO-{i:02d} PASS",result.stdout)
                if i in expected:
                    self.assertIn(expected[i],result.stdout)

    def test_real_notebook_kernels(self):
        if os.getenv("MATH_REQUIRE_JUPYTER") != "1":
            self.skipTest("Required by Math Studio CI, optional locally")
        import nbformat
        from nbclient import NotebookClient
        self.assertEqual(len(NOTEBOOKS),18)
        for i,path in enumerate(NOTEBOOKS,1):
            with self.subTest(path=path.name):
                nb=nbformat.read(path,as_version=4)
                nbformat.validate(nb)
                out=NotebookClient(nb,timeout=90,kernel_name="python3").execute()
                stdout="\n".join(o["text"] for c in out.cells if c.cell_type=="code"
                                 for o in c.outputs if o.output_type=="stream" and o.name=="stdout")
                self.assertIn(f"MATH-STUDIO-{i:02d} PASS",stdout)

    def test_slide_and_notebook_bridge(self):
        for i,path in enumerate(NOTEBOOKS,1):
            with self.subTest(path=path.name):
                nb=json.loads(path.read_text())
                md="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="markdown")
                slide=(COURSE/"slides"/"lessons"/(path.stem+".md")).read_text()
                self.assertIn("## 进阶理解 ·",md)
                self.assertIn("# 进阶理解 ·",slide)
                title=next(line[3:] for line in md.splitlines() if line.startswith("## 进阶理解 ·"))
                self.assertIn("# "+title,slide)
                self.assertEqual(slide.count(f"routeAlias: lesson-{i:02d}"),1)
                self.assertIn("参考答案",md)

    def test_cross_page_fragment_contract(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)
            (out/"lesson.html").write_text('<section id="practice">Exercise</section>')
            self.assertTrue(local_target_exists(out,"lesson.html"))
            self.assertTrue(local_target_exists(out,"lesson.html#practice"))
            self.assertFalse(local_target_exists(out,"lesson.html#absent"))
            self.assertFalse(local_target_exists(out,"missing.html#practice"))

    def test_build_and_link_download_contract(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"dist"
            result=subprocess.run([sys.executable,str(COURSE/"courseware"/"build.py"),"--output",str(out)],capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(len(list(out.glob("lesson-*.html"))),18)
            self.assertEqual(len(list((out/"notebooks").glob("*.ipynb"))),18)
            for path in NOTEBOOKS:
                self.assertEqual(path.read_bytes(),(out/"notebooks"/path.name).read_bytes())
            for path in out.glob("*.html"):
                with self.subTest(path=path.name):
                    parser=LocalLinks()
                    parser.feed(path.read_text())
                    for href in parser.links:
                        self.assertTrue(local_target_exists(out,href),f"{path}: {href}")
                    self.assertTrue(set(parser.hashes)<=parser.ids)
            page=(out/"lesson-17.html").read_text()
            for label in ("Bode 幅频图","Bode 相频图","Nyquist 频率轨迹","data-slide","17-control.ipynb"):
                self.assertIn(label,page)
            worker_config=json.loads((COURSE/"wrangler.jsonc").read_text())
            self.assertEqual(worker_config["name"],"sre-lab")
            self.assertEqual(worker_config["assets"]["directory"],"./dist")
            self.assertEqual(worker_config["assets"]["not_found_handling"],"404-page")
            self.assertNotIn("evidence/", "\n".join(str(p.relative_to(out)) for p in out.rglob("*")))

    def test_markdown_escapes_html(self):
        # Exercise the actual renderer in a fresh interpreter, not a duplicate parser.
        command="from render import markdown; print(markdown(<SOURCE>))".replace('<SOURCE>',repr('<script>alert(1)</script>\n\n**safe**'))
        result=subprocess.run([sys.executable,"-c",command],cwd=COURSE/"courseware",capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertNotIn("<script>",result.stdout)
        self.assertIn("&lt;script&gt;",result.stdout)
        self.assertIn("<strong>safe</strong>",result.stdout)


if __name__=="__main__":
    unittest.main()
