"""Offline CLI tests with synthetic Observer JSONL files."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'hubble_envelope.py'


class EnvelopeCLITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.flows = self.root / 'flows.jsonl'
        self.flows.write_text('{"flow":{"source":{"pod_name":"sample-secret"}}}\n')

    def run_cli(self, *args, expected=0):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.flows), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertNotIn('sample-secret', result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_flow_file(self):
        report = self.run_cli()
        self.assertEqual(report['flow_records'], 1)
        self.assertEqual(report['loss_status'], 'UNKNOWN')
        self.assertEqual(report['data_plane'], 'NOT_VERIFIED')
        self.assertFalse(report['diagnostics_supplied'])

    def test_separate_diagnostics(self):
        diagnostic = self.root / 'diagnostics.jsonl'
        diagnostic.write_text('{"node_status":{}}\n{"lost_events":{}}\n')
        report = self.run_cli('--diagnostics', str(diagnostic))
        self.assertTrue(report['diagnostics_supplied'])
        self.assertEqual(report['node_status_records'], 1)
        self.assertEqual(report['loss_status'], 'REPORTED')
        self.assertEqual(report['flow_records'], 1)

    def test_empty(self):
        self.flows.write_text('')
        self.assertEqual(self.run_cli(expected=1)['input_status'], 'EMPTY')

    def test_malformed_diagnostics(self):
        diagnostic = self.root / 'diagnostics.jsonl'
        diagnostic.write_text('sample-secret\n')
        report = self.run_cli('--diagnostics', str(diagnostic), expected=1)
        self.assertEqual(report['input_status'], 'INVALID')
        self.assertEqual(report['invalid_records'], 1)

    def test_missing_file(self):
        self.flows.unlink()
        self.assertEqual(self.run_cli(expected=1)['input_status'], 'UNREADABLE')

    def test_invalid_utf8(self):
        self.flows.write_bytes(b'\xff')
        self.assertEqual(self.run_cli(expected=1)['input_status'], 'UNREADABLE')

    def test_original_file_unchanged(self):
        before = self.flows.read_bytes()
        self.run_cli()
        self.assertEqual(self.flows.read_bytes(), before)
