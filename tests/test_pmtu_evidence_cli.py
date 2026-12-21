"""Offline PMTU verifier regressions; never invoke the live lab."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class EvidenceCLIContractTests(unittest.TestCase):
    def test_non_object_metadata_is_not_verified(self):
        for script in ("verify_pmtu_evidence.py", "verify_pmtu_tcp_evidence.py"):
            for file, invalid in (
                ("result.json", []), ("result.json", None),
                ("result.json", 42), ("environment.json", []),
            ):
                with self.subTest(script=script, file=file, invalid=invalid):
                    with tempfile.TemporaryDirectory() as directory:
                        folder = Path(directory)
                        (folder / "result.json").write_text(json.dumps({
                            "result": "PASS", "namespaces_remaining": []
                        }), encoding="utf-8")
                        (folder / file).write_text(json.dumps(invalid), encoding="utf-8")
                        proc = subprocess.run(
                            [sys.executable, str(SCRIPTS / script), directory],
                            capture_output=True, text=True, timeout=10, check=False,
                        )
                    self.assertEqual(proc.returncode, 1, proc.stderr)
                    self.assertEqual(proc.stdout, "")
                    self.assertTrue(proc.stderr.startswith("NOT_VERIFIED: "), proc.stderr)
                    self.assertIn(f"{file}: expected a JSON object", proc.stderr)
                    self.assertNotIn("Traceback", proc.stderr)

    @staticmethod
    def _run(script, root):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / script), str(root)],
            capture_output=True, text=True, timeout=10, check=False,
        )

    def _check_rejected(self, proc, message):
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertTrue(proc.stderr.startswith("NOT_VERIFIED: "), proc.stderr)
        self.assertIn(message, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_invalid_scope_type_is_not_verified(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "result.json").write_text('{"result":"PASS","namespaces_remaining":[]}')
            for scope in (None, 42, []):
                with self.subTest(scope=scope):
                    (root / "environment.json").write_text(json.dumps({"scope": scope}))
                    self._check_rejected(
                        self._run("verify_pmtu_evidence.py", root), "unexpected lab scope",
                    )

    def test_invalid_http_metadata_is_not_verified(self):
        import hashlib

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "result.json").write_text('{"result":"PASS","namespaces_remaining":[]}')
            (root / "environment.json").write_text(json.dumps({
                "scope": "one isolated runner with three Linux namespaces, NOT separate VMs",
            }))
            (root / "SHA256SUMS").write_text(
                "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                        for p in sorted(root.iterdir()))
            )
            phase = root / "baseline"
            phase.mkdir()
            (phase / "status.json").write_text('{"phase":"baseline","status":"PASS"}')
            for invalid, expected in (
                ([], "expected a JSON object"),
                ({"upload": []}, "upload.ok must be a boolean"),
                ({"upload": {"ok": "false"}}, "upload.ok must be a boolean"),
                ({"upload": {"ok": 1}}, "upload.ok must be a boolean"),
            ):
                with self.subTest(invalid=invalid):
                    (phase / "http.json").write_text(json.dumps(invalid))
                    self._check_rejected(
                        self._run("verify_pmtu_tcp_evidence.py", root), expected,
                    )
