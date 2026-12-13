"""Verify independent LLM Studio labs, including real CPU tensor paths."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "courses" / "llm-studio"
NOTEBOOKS = sorted((COURSE / "notebooks").glob("*.ipynb"))
TORCH_LESSONS = {6, 7, 8, 10}
MARKERS = [
        "byte tokenizer roundtrip verified",
        "BPE merges and reversibility verified",
        "document split and packed targets verified",
        "masked language model objective verified",
        "RoPE relative position identity verified",
        "handwritten GPT causal invariance verified",
        "tiny GPT pretraining verified",
        "accumulation and checkpoint verified",
        "decoding strategies and stopping verified",
        "KV cache logits equivalence verified",
        "inference memory budget and quantization verified",
        "serving scheduler simulation verified",
        "evaluation metrics and tradeoff verified",
]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def cell_source(cell):
    return "".join(cell["source"])


def program(path):
    return "\n\n".join(cell_source(c) for c in read(path)["cells"]
                         if c["cell_type"] == "code")


class LLMStudioCourseTest(unittest.TestCase):
    def test_notebook_integrity(self):
        self.assertEqual(len(NOTEBOOKS), 13)
        for i, path in enumerate(NOTEBOOKS, 1):
            with self.subTest(path=path.name):
                nb = read(path)
                self.assertEqual(nb["nbformat"], 4)
                self.assertGreaterEqual(nb["nbformat_minor"], 5)
                self.assertEqual(nb["metadata"]["kernelspec"]["name"], "python3")
                info = nb["metadata"]["course"]
                self.assertEqual(info["number"], i)
                self.assertEqual(info["dependency"], "torch" if i in TORCH_LESSONS else "stdlib")
                self.assertEqual(path.name, f"{i:02d}-{info['slug']}.ipynb")
                ids = [c["id"] for c in nb["cells"]]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertIn("experiment", ids)
                for c in nb["cells"]:
                    self.assertIn(c["cell_type"], ("code", "markdown"))
                    if c["cell_type"] == "code":
                        self.assertEqual(c["outputs"], [])
                        self.assertIsNone(c["execution_count"])
                        compile(cell_source(c), str(path), "exec")
                md = "\n".join(cell_source(c) for c in nb["cells"] if c["cell_type"] == "markdown")
                for heading in ("## 原理与推导", "## 实验", "## 动手练习", "## 参考答案"):
                    self.assertIn(heading, md)

    def test_shared_model_definition(self):
        definitions = []
        for i in (6, 7, 10):
            nb = read(NOTEBOOKS[i-1])
            definitions.append(next(cell_source(c) for c in nb["cells"] if c["id"] == "model"))
        self.assertEqual(definitions[0], definitions[1])
        self.assertEqual(definitions[0], definitions[2])

    def run_lab(self, path, marker, stdlib):
        command = [sys.executable] + (["-S"] if stdlib else []) + ["-c", program(path)]
        result = subprocess.run(command, cwd=COURSE, capture_output=True,
                                text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr + "\n" + result.stdout)
        self.assertIn(marker, result.stdout)

    def test_stdlib_notebooks(self):
        self.assertEqual(len(NOTEBOOKS), len(MARKERS))
        for i, (path, marker) in enumerate(zip(NOTEBOOKS, MARKERS), 1):
            if i not in TORCH_LESSONS:
                with self.subTest(path=path.name):
                    self.run_lab(path, marker, stdlib=True)

    def test_torch_cpu_notebooks(self):
        self.assertEqual(len(NOTEBOOKS), len(MARKERS))
        if importlib.util.find_spec("torch") is None:
            if os.getenv("LLM_STUDIO_REQUIRE_TORCH") == "1":
                self.fail("Strict CPU gate requires PyTorch")
            self.skipTest("PyTorch not installed; four real tensor labs not executed")
        for i in sorted(TORCH_LESSONS):
            with self.subTest(path=NOTEBOOKS[i-1].name):
                self.run_lab(NOTEBOOKS[i-1], MARKERS[i-1], stdlib=False)

    def test_jupyter_kernel(self):
        if os.getenv("LLM_STUDIO_REQUIRE_JUPYTER") != "1":
            self.skipTest("Jupyter kernel gate is opt-in locally and required in course CI")
        import nbformat
        from nbclient import NotebookClient

        self.assertEqual(len(NOTEBOOKS), len(MARKERS))
        for path, marker in zip(NOTEBOOKS, MARKERS):
            with self.subTest(path=path.name):
                nb = nbformat.read(path, as_version=4)
                nbformat.validate(nb)
                result = NotebookClient(
                    nb, timeout=120, kernel_name="python3",
                    resources={"metadata": {"path": str(path.parent)}}
                ).execute()
                stdout = "\n".join(
                    o["text"] for c in result.cells if c.cell_type == "code"
                    for o in c.outputs
                    if o.output_type == "stream" and o.name == "stdout"
                )
                self.assertIn(marker, stdout)
                # Execute in memory; checked-in notebook remains output-free.
                self.assertTrue(all(not c.get("outputs") for c in read(path)["cells"]))

    def test_navigation_and_slides(self):
        readme = (COURSE / "README.md").read_text(encoding="utf-8")
        slides = (COURSE / "slides" / "slides.md").read_text(encoding="utf-8")
        index = (ROOT / "courses" / "README.md").read_text(encoding="utf-8")
        root = (ROOT / "README.md").read_text(encoding="utf-8")
        prior = (ROOT / "courses" / "deep-learning" / "README.md").read_text(encoding="utf-8")
        self.assertIn("courses/llm-studio/README.md", root)
        self.assertIn("courses/README.md", root)
        self.assertIn("../llm-studio/README.md", prior)
        for rel in ("math-for-programmers", "ai-foundations", "deep-learning", "llm-studio"):
            self.assertIn(f"({rel}/README.md)", index)
        self.assertEqual(len(NOTEBOOKS), 13)
        for i, path in enumerate(NOTEBOOKS, 1):
            with self.subTest(path=path.name):
                self.assertIn(f"(notebooks/{path.name})", readme)
                self.assertIn(f"notebooks/{path.name}", slides)
                self.assertEqual(slides.count(f"routeAlias: lesson-{i:02d}\n"), 1)
                self.assertIn(f'to="lesson-{i:02d}"', slides)
        self.assertEqual(slides.count("routeAlias: lesson-"), 13)
        shared = ROOT / "courses" / "ai-foundations" / "slides"
        self.assertEqual(read(shared / "package-lock.json")["packages"][""]["dependencies"],
                         read(shared / "package.json")["dependencies"])


if __name__ == "__main__":
    unittest.main()
