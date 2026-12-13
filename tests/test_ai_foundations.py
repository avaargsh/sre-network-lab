"""AI Foundations offline course integrity and executable examples."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "courses" / "ai-foundations"
NOTEBOOKS = sorted((COURSE / "notebooks").glob("*.ipynb"))


class AIFoundationsTest(unittest.TestCase):
    def test_notebook_structure(self):
        self.assertEqual(len(NOTEBOOKS), 11)
        for number, path in enumerate(NOTEBOOKS, 1):
            with self.subTest(path=path.name):
                nb = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(nb["nbformat"], 4)
                self.assertGreaterEqual(nb["nbformat_minor"], 5)
                self.assertEqual(nb["metadata"]["kernelspec"]["name"], "python3")
                info = nb["metadata"]["course"]
                self.assertEqual(info["number"], number)
                self.assertEqual(path.name, f"{number:02d}-{info['slug']}.ipynb")
                ids = [cell["id"] for cell in nb["cells"]]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(any(c["cell_type"] == "code" for c in nb["cells"]))
                for cell in nb["cells"]:
                    self.assertIn(cell["cell_type"], ("code", "markdown"))
                    if cell["cell_type"] == "code":
                        self.assertIsNone(cell["execution_count"])
                        self.assertEqual(cell["outputs"], [])
                for heading in ("## 实验", "## 动手练习", "## 参考答案"):
                    self.assertIn(heading, "".join(
                        "".join(c["source"]) for c in nb["cells"]
                        if c["cell_type"] == "markdown"))

    def test_notebooks_run_independently(self):
        self.assertEqual(len(NOTEBOOKS), 11)
        expected = ["astar (3", "GA 12", "PSO best", "MCTS B",
                    "unsatisfiable True", "exact 0.1538", "L1/L2",
                    "centers", "AdaBoost next weights", "V*", "Matching pennies"]
        for path, marker in zip(NOTEBOOKS, expected):
            with self.subTest(path=path.name):
                nb = json.loads(path.read_text(encoding="utf-8"))
                source = "\n\n".join("".join(c["source"]) for c in nb["cells"]
                                     if c["cell_type"] == "code")
                result = subprocess.run([sys.executable, "-S", "-c", source],
                                        capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(marker, result.stdout)

    def test_navigation_and_slide_coverage(self):
        readme = (COURSE / "README.md").read_text(encoding="utf-8")
        slides = (COURSE / "slides" / "slides.md").read_text(encoding="utf-8")
        root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("courses/ai-foundations/README.md", root_readme)
        for i, path in enumerate(NOTEBOOKS, 1):
            with self.subTest(path=path.name):
                self.assertIn(f"(notebooks/{path.name})", readme)
                self.assertIn(f"notebooks/{path.name}", slides)
                self.assertEqual(slides.count(f"routeAlias: lesson-{i:02d}\n"), 1)
                self.assertIn(f'to="lesson-{i:02d}"', slides)
        self.assertEqual(slides.count("routeAlias: lesson-"), 11)
        manifest = json.loads((COURSE / "slides" / "package.json").read_text())
        self.assertIn("@slidev/cli", manifest["dependencies"])
        lock = json.loads((COURSE / "slides" / "package-lock.json").read_text())
        self.assertEqual(lock["packages"][""]["dependencies"], manifest["dependencies"])


if __name__ == "__main__":
    unittest.main()
