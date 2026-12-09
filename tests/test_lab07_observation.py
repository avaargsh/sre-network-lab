"""Tests for normalized synthetic observations, not Hubble API fixtures."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from lab07_observation import assess


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.record = dict(schema_version=1, phase='baseline', probe='ALLOWED',
                           observation='AVAILABLE', loss='NONE_REPORTED',
                           verdicts=['FORWARDED'])

    def test_baseline(self):
        self.assertEqual(assess(self.record), 'SYNTHETIC_CONSISTENT')

    def test_fault(self):
        self.record.update(phase='fault', probe='DENIED', verdicts=['DROPPED'])
        self.assertEqual(assess(self.record), 'SYNTHETIC_CONSISTENT')

    def test_recovery(self):
        self.record.update(phase='recovery')
        self.assertEqual(assess(self.record), 'SYNTHETIC_CONSISTENT')

    def test_empty(self):
        self.record['verdicts'] = []
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_loss(self):
        self.record['loss'] = 'REPORTED'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_unknown_loss(self):
        self.record['loss'] = 'UNKNOWN'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_unavailable(self):
        self.record['observation'] = 'UNAVAILABLE'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_contradiction(self):
        self.record['verdicts'].append('DROPPED')
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_probe_mismatch(self):
        self.record['probe'] = 'DENIED'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_invalid(self):
        for value in (None, [], {}, dict(self.record, schema_version=True),
                      dict(self.record, verdicts='FORWARDED'),
                      dict(self.record, phase=[])):
            with self.subTest(value=value):
                self.assertEqual(assess(value), 'NOT_VERIFIED')
