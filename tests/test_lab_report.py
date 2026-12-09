"""Offline report CLI contract using synthetic collector artifacts."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "report_lab_evidence.py"


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "demo"
        self.root.mkdir()
        self.build("dns", ("baseline", "fault", "recovery"))

    def build(self, scenario, phases):
        (self.root / "environment.json").write_text(
            json.dumps(dict(run_id="demo", scenario=scenario)), encoding="utf-8")
        for phase in phases:
            directory = self.root / phase
            directory.mkdir(exist_ok=True)
            (directory / "phase-status.json").write_text(json.dumps(dict(
                run_id="demo", scenario=scenario, phase=phase,
                probe_status="PASS", probe_exit_code=0)), encoding="utf-8")
            for name in ("lab-probe.out", "lab-probe.err", "command-status.tsv"):
                (directory / name).write_text("synthetic\n", encoding="utf-8")
            self.seal(directory)

    def seal(self, directory):
        lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.name}\n"
                 for p in sorted(directory.iterdir()) if p.name != "SHA256SUMS"]
        (directory / "SHA256SUMS").write_text("".join(lines), encoding="ascii")

    def run_report(self, expected, fmt="json"):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root),
                                 "--format", fmt], capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        return json.loads(result.stdout) if fmt == "json" else result.stdout

    def test_dns_report(self):
        report = self.run_report(0)
        self.assertEqual(report["status"], "OFFLINE_CHECKS_PASS")
        self.assertEqual(report["metadata"], "PASS")
        self.assertEqual(report["data_plane"], "NOT_VERIFIED")
        self.assertEqual(len(report["phases"]), 3)

    def test_policy_report(self):
        self.build("network-policy", ("baseline", "ingress", "egress", "additive", "recovery"))
        self.assertEqual(len(self.run_report(0)["phases"]), 5)

    def test_tampered_phase(self):
        (self.root / "fault" / "lab-probe.out").write_text("modified")
        report = self.run_report(1)
        self.assertEqual(report["phases"]["fault"], "NOT_VERIFIED")
        self.assertEqual(report["phases"]["recovery"], "PASS")
        self.assertEqual(report["metadata"], "NOT_VERIFIED")

    def test_missing_recovery(self):
        (self.root / "recovery" / "SHA256SUMS").unlink()
        self.assertEqual(self.run_report(1)["phases"]["recovery"], "NOT_VERIFIED")

    def test_wrong_metadata_even_with_matching_hash(self):
        phase = self.root / "fault"
        (phase / "phase-status.json").write_text("{}")
        self.seal(phase)
        report = self.run_report(1)
        self.assertEqual(report["phases"]["fault"], "PASS")
        self.assertEqual(report["metadata"], "NOT_VERIFIED")

    def test_bad_environment(self):
        (self.root / "environment.json").write_text("[]")
        self.assertEqual(self.run_report(1)["status"], "NOT_VERIFIED")

    def test_symlink_environment(self):
        path = self.root / "environment.json"
        target = self.root.parent / "outside.json"
        path.rename(target)
        path.symlink_to(target)
        self.assertEqual(self.run_report(1)["status"], "NOT_VERIFIED")

    def test_markdown_boundaries(self):
        report = self.run_report(0, "markdown")
        self.assertIn("OFFLINE_CHECKS_PASS", report)
        self.assertIn("NOT_VERIFIED", report)
        self.assertIn("recovery", report)

    def test_no_mutation(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.run_report(0)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
