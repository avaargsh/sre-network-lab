"""CPU-only teaching contract; real distributed CPU lab has its own strict CI step."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "courses" / "ai-infra"
NOTEBOOKS = sorted((COURSE / "notebooks").glob("*.ipynb"))

class AIInfraCourseTest(unittest.TestCase):
    def test_course_manifest(self):
        self.assertEqual(len(NOTEBOOKS), 18)
        index = (ROOT / "courses/README.md").read_text(encoding="utf-8")
        readme = (COURSE / "README.md").read_text(encoding="utf-8")
        slides = (COURSE / "slides/slides.md").read_text(encoding="utf-8")
        self.assertIn("(ai-infra/README.md)", index)
        self.assertIn("88 讲", index)
        self.assertIn("courses/ai-infra/README.md", (ROOT / "README.md").read_text(encoding="utf-8"))
        for i, p in enumerate(NOTEBOOKS, 1):
            with self.subTest(notebook=p.name):
                nb = json.loads(p.read_text(encoding="utf-8"))
                self.assertEqual(nb["metadata"]["course"]["number"], i)
                self.assertEqual(nb["metadata"]["course"]["dependency"], "stdlib")
                self.assertEqual(nb["nbformat"], 4)
                self.assertIn(f"(notebooks/{p.name})", readme)
                self.assertIn(f"notebooks/{p.name}", slides)
                self.assertEqual(slides.count(f"routeAlias: lesson-{i:02d}\n"), 1)
                self.assertIn(f'to="lesson-{i:02d}"', slides)
                self.assertEqual(len({c["id"] for c in nb["cells"]}), len(nb["cells"]))
                for c in nb["cells"]:
                    if c["cell_type"] == "code":
                        self.assertEqual(c["outputs"], [])
                        self.assertIsNone(c["execution_count"])
                        compile("".join(c["source"]), str(p), "exec")
        self.assertTrue((COURSE / "labs/ddp_cpu.py").is_file())
        self.assertTrue((COURSE / "labs/collectives_cpu.py").is_file())

    def test_stdlib_labs(self):
        self.assertEqual(len(NOTEBOOKS), 18)
        for i, p in enumerate(NOTEBOOKS, 1):
            with self.subTest(notebook=p.name):
                nb = json.loads(p.read_text(encoding="utf-8"))
                code = "\n\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
                r = subprocess.run([sys.executable, "-S", "-c", code], cwd=COURSE, capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                self.assertIn(f"AI-INFRA-{i:02d} PASS", r.stdout)

    def test_real_kernel(self):
        if os.getenv("AI_INFRA_REQUIRE_JUPYTER") != "1":
            self.skipTest("Kernel execution required in dedicated CI; opt-in locally")
        import nbformat
        from nbclient import NotebookClient
        self.assertEqual(len(NOTEBOOKS), 18)
        for i, p in enumerate(NOTEBOOKS, 1):
            with self.subTest(notebook=p.name):
                nb = nbformat.read(p, as_version=4)
                nbformat.validate(nb)
                out = NotebookClient(nb, timeout=60, kernel_name="python3").execute()
                stdout = "\n".join(o["text"] for c in out.cells if c.cell_type == "code"
                                  for o in c.outputs if o.output_type == "stream" and o.name == "stdout")
                self.assertIn(f"AI-INFRA-{i:02d} PASS", stdout)

if __name__ == "__main__":
    unittest.main()
