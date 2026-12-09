"""Offline metadata contract tests; no cluster or network access."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_lab_metadata.py"


class LabMetadataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "demo"
        self.root.mkdir()
        self.scenario = "dns"
        self.write("environment.json", {"run_id": "demo", "scenario": "dns"})
        for phase in ("baseline", "fault", "recovery"):
            self.phase(phase)

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")

    def phase(self, directory, **overrides):
        record = dict(run_id="demo", scenario=self.scenario, phase=directory,
                      probe_exit_code=0, probe_status="PASS")
        record.update(overrides)
        self.write(directory + "/phase-status.json", record)

    def verify(self, success):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        self.assertIn("METADATA_PASS" if success else "NOT_VERIFIED",
                      result.stdout + result.stderr)

    def test_dns_three_phase_legacy_metadata(self):
        self.verify(True)

    def test_service_three_phase_legacy_metadata(self):
        self.scenario = "service"
        self.write("environment.json", {"run_id": "demo", "scenario": "service"})
        for phase in ("baseline", "fault", "recovery"):
            self.phase(phase)
        self.verify(True)

    def test_policy_five_phase_legacy_metadata(self):
        self.scenario = "network-policy"
        self.write("environment.json", {"run_id": "demo", "scenario": self.scenario})
        (self.root / "fault" / "phase-status.json").unlink()
        (self.root / "fault").rmdir()
        for phase in ("baseline", "ingress", "egress", "additive", "recovery"):
            self.phase(phase)
        self.verify(True)

    def test_missing_recovery(self):
        (self.root / "recovery" / "phase-status.json").unlink()
        self.verify(False)

    def test_wrong_run(self):
        self.phase("recovery", run_id="other")
        self.verify(False)

    def test_wrong_scenario(self):
        self.phase("fault", scenario="service")
        self.verify(False)

    def test_wrong_phase(self):
        self.phase("fault", phase="baseline")
        self.verify(False)

    def test_nonzero_probe_claimed_pass(self):
        self.phase("fault", probe_exit_code=1)
        self.verify(False)

    def test_boolean_is_not_exit_code(self):
        self.phase("fault", probe_exit_code=False)
        self.verify(False)

    def test_not_verified(self):
        self.phase("fault", probe_exit_code=3, probe_status="NOT_VERIFIED")
        self.verify(False)

    def test_non_object(self):
        self.write("fault/phase-status.json", [])
        self.verify(False)

    def test_invalid_json(self):
        (self.root / "fault" / "phase-status.json").write_text("{", encoding="utf-8")
        self.verify(False)

    def test_unsupported_scenario(self):
        self.write("environment.json", {"run_id": "demo", "scenario": "envoy-503"})
        self.verify(False)
