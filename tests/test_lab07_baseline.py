"""Offline LAB-07 positive baseline receipt contract."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from lab07_baseline import assess


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.record = dict(schema_version=1, scenario='cilium-policy',
                           phase='baseline', probes=[
            dict(path=path, exit_code=0, http_status=200, body='sre-lab07-ok')
            for path in ('pod-ip', 'cluster-ip', 'service-dns')
        ])

    def test_complete(self):
        self.assertEqual(assess(self.record), 'BASELINE_RECEIPTS_CONSISTENT')

    def test_missing(self):
        self.record['probes'].pop()
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_duplicate(self):
        self.record['probes'][2]['path'] = 'pod-ip'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_wrong_body(self):
        self.record['probes'][0]['body'] = 'prefix-sre-lab07-ok'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_wrong_status(self):
        self.record['probes'][1]['http_status'] = 503
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_exit_code(self):
        for code in (6, 28, False, '0'):
            with self.subTest(code=code):
                self.record['probes'][2]['exit_code'] = code
                self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_invalid(self):
        for record in (None, [], {}, dict(self.record, schema_version=True),
                       dict(self.record, phase='recovery'),
                       dict(self.record, probes=[{}]),
                       dict(self.record, probes='invalid')):
            with self.subTest(record=record):
                self.assertEqual(assess(record), 'NOT_VERIFIED')
