"""Offline and real CPU training checks for the Deep Learning Studio."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "courses" / "deep-learning"
NOTEBOOKS = sorted((COURSE / "notebooks").glob("*.ipynb"))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def code(path):
    return "\n\n".join("".join(c["source"]) for c in read(path)["cells"]
                         if c["cell_type"] == "code")


class DeepLearningCourseTest(unittest.TestCase):
    def test_notebook_integrity(self):
        self.assertEqual(len(NOTEBOOKS), 16)
        for i, path in enumerate(NOTEBOOKS, 1):
            with self.subTest(path=path.name):
                nb = read(path)
                self.assertEqual(nb["nbformat"], 4)
                self.assertGreaterEqual(nb["nbformat_minor"], 5)
                self.assertEqual(nb["metadata"]["kernelspec"]["name"], "python3")
                info = nb["metadata"]["course"]
                self.assertEqual(info["number"], i)
                self.assertEqual(path.name, f"{i:02d}-{info['slug']}.ipynb")
                self.assertEqual(info["dependency"], "stdlib" if i <= 14 else "torch")
                ids = [c["id"] for c in nb["cells"]]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(any(c["cell_type"] == "code" for c in nb["cells"]))
                for c in nb["cells"]:
                    self.assertIn(c["cell_type"], ("code", "markdown"))
                    if c["cell_type"] == "code":
                        self.assertEqual(c["outputs"], [])
                        self.assertIsNone(c["execution_count"])
                        compile("".join(c["source"]), str(path), "exec")
                markdown = "".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")
                for heading in ("## 实验", "## 动手练习", "## 参考答案"):
                    self.assertIn(heading, markdown)

    def test_stdlib_notebooks(self):
        self.assertEqual(len(NOTEBOOKS), 16)
        expected = ["perceptron", "activation gradient checked", "XOR probabilities",
                    "stable cross entropy", "autodiff", "analytical",
                    "optimizer trajectories", "initialization scale", "normalization axes",
                    "regularization demo", "convolution map", "recurrent state",
                    "causal attention", "multihead causal residual"]
        for path, marker in zip(NOTEBOOKS[:14], expected):
            with self.subTest(path=path.name):
                result = subprocess.run([sys.executable, "-S", "-c", code(path)],
                                        capture_output=True, text=True, timeout=45)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(marker, result.stdout)

    def test_torch_cpu_training(self):
        self.assertEqual(len(NOTEBOOKS), 16)
        if importlib.util.find_spec("torch") is None:
            if os.getenv("DEEP_LEARNING_REQUIRE_TORCH") == "1":
                self.fail("Strict CPU training gate requires PyTorch")
            self.skipTest("PyTorch not installed; two real training labs not executed")
        expected = ["PyTorch training verified", "tiny causal language model verified"]
        for path, marker in zip(NOTEBOOKS[14:], expected):
            with self.subTest(path=path.name):
                result = subprocess.run([sys.executable, "-c", code(path)],
                                        capture_output=True, text=True, timeout=120)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(marker, result.stdout)

    def test_navigation_and_slides(self):
        self.assertEqual(len(NOTEBOOKS), 16)
        readme = (COURSE / "README.md").read_text(encoding="utf-8")
        slides = (COURSE / "slides" / "slides.md").read_text(encoding="utf-8")
        root = (ROOT / "README.md").read_text(encoding="utf-8")
        index = (ROOT / "courses" / "README.md").read_text(encoding="utf-8")
        self.assertIn("courses/deep-learning/README.md", root)
        self.assertIn("courses/README.md", root)
        for rel in ("math-for-programmers", "ai-foundations", "deep-learning"):
            self.assertIn(f"({rel}/README.md)", index)
        self.assertIn("../deep-learning/README.md",
                      (ROOT / "courses" / "ai-foundations" / "README.md").read_text(encoding="utf-8"))
        for i, path in enumerate(NOTEBOOKS, 1):
            with self.subTest(path=path.name):
                self.assertIn(f"(notebooks/{path.name})", readme)
                self.assertIn(f"notebooks/{path.name}", slides)
                self.assertEqual(slides.count(f"routeAlias: lesson-{i:02d}\n"), 1)
                self.assertIn(f'to="lesson-{i:02d}"', slides)
        self.assertEqual(slides.count("routeAlias: lesson-"), 16)
        shared = ROOT / "courses" / "ai-foundations" / "slides"
        self.assertEqual(read(shared / "package-lock.json")["packages"][""]["dependencies"],
                         read(shared / "package.json")["dependencies"])


if __name__ == "__main__":
    unittest.main()
