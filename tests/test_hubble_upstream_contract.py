"""Reduced synthetic fixtures based on Cilium v1.20.5 printer contracts.

Reference: hubble/pkg/printer/printer_test.go, blob 0e904d041a695e47e295974f58c6a5eca06aa7b6.
These are authored format examples, not live traffic or copied full upstream fixtures.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'hubble_envelope.py'


class UpstreamFormatTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.flows = self.root / 'flows.jsonl'
        self.diagnostics = self.root / 'diagnostics.jsonl'

    def write_records(self, path, records):
        path.write_text(''.join(json.dumps(r) + '\n' for r in records), encoding='utf-8')

    def run_summary(self, expected, diagnostics=False):
        command = [sys.executable, str(SCRIPT), str(self.flows)]
        if diagnostics:
            command += ['--diagnostics', str(self.diagnostics)]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, expected, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['data_plane'], 'NOT_VERIFIED')
        return report

    def test_jsonpb_wrapped_and_trace_flow(self):
        self.write_records(self.flows, [
            {'flow': {'verdict': 'FORWARDED', 'time': '2000-01-01T00:00:00Z'}},
            {'flow': {'verdict': 'DROPPED', 'ip_trace_id': {'trace_id': '42', 'ip_option_type': 136}}},
        ])
        report = self.run_summary(0)
        self.assertEqual(report['flow_records'], 2)
        self.assertEqual(report['loss_status'], 'UNKNOWN')

    def test_jsonpb_loss_notification_separate_stream(self):
        self.write_records(self.flows, [{'flow': {'verdict': 'FORWARDED'}}])
        self.write_records(self.diagnostics, [
            {'lost_events': {'source': 'HUBBLE_RING_BUFFER', 'num_events_lost': '2', 'cpu': 0},
             'time': '2000-01-01T00:00:01Z'},
        ])
        report = self.run_summary(0, diagnostics=True)
        self.assertEqual(report['flow_records'], 1)
        self.assertEqual(report['loss_notices'], 1)
        self.assertEqual(report['loss_status'], 'REPORTED')

    def test_legacy_unwrapped_flow_rejected(self):
        self.write_records(self.flows, [{'verdict': 'FORWARDED', 'time': '2000-01-01T00:00:00Z'}])
        report = self.run_summary(1)
        self.assertEqual(report['input_status'], 'INVALID')
        self.assertEqual(report['flow_records'], 0)
