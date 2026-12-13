"""Exercise the shipped classroom samples with the real offline CLI."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / 'scenarios/cilium-policy/samples'
SCRIPT = ROOT / 'scripts/hubble_envelope.py'


class ClassroomTests(unittest.TestCase):
    def summarize(self, name, expected, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), str(SAMPLES / name), *args],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, expected, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['data_plane'], 'NOT_VERIFIED')
        return report

    def test_flow_only(self):
        report = self.summarize('flows.jsonl', 0)
        self.assertEqual(report['input_status'], 'PARSED')
        self.assertEqual(report['flow_records'], 2)
        self.assertEqual(report['loss_status'], 'UNKNOWN')

    def test_diagnostics(self):
        report = self.summarize('flows.jsonl', 0, '--diagnostics',
                                str(SAMPLES / 'diagnostics.jsonl'))
        self.assertEqual(report['flow_records'], 2)
        self.assertEqual(report['loss_notices'], 1)
        self.assertEqual(report['node_status_records'], 1)
        self.assertEqual(report['loss_status'], 'REPORTED')

    def test_invalid(self):
        report = self.summarize('mixed-invalid.jsonl', 1)
        self.assertEqual(report['input_status'], 'INVALID')
        self.assertEqual(report['flow_records'], 1)
        self.assertEqual(report['invalid_records'], 1)
