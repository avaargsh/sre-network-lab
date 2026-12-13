"""Unit tests for composing independent offline baseline checks."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from report_lab07_baseline import report


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.root = Path('synthetic-baseline')
        self.integrity = self.enterContext(patch('report_lab07_baseline.verify', return_value=22))
        self.audit = self.enterContext(patch('report_lab07_baseline.audit', return_value='SAME_NODE_SNAPSHOT'))

    def test_historical_same_node(self):
        result = report(self.root)
        self.assertEqual(result['status'], 'OFFLINE_CHECKS_PASS')
        self.assertEqual(result['integrity'], 'PASS')
        self.assertEqual(result['snapshot'], 'PASS')
        self.assertEqual(result['placement'], 'SAME_NODE_SNAPSHOT')
        self.assertEqual(result['file_count'], 22)
        self.assertEqual(result['data_plane'], 'NOT_VERIFIED')
        self.assertEqual(result['authenticity'], 'NOT_VERIFIED')

    def test_strict_same_node(self):
        result = report(self.root, require_distinct_nodes=True)
        self.assertEqual(result['status'], 'NOT_VERIFIED')
        self.assertEqual(result['snapshot'], 'PASS')
        self.assertEqual(result['placement'], 'SAME_NODE_SNAPSHOT')
        self.assertEqual(result['placement_requirement'], 'NOT_VERIFIED')

    def test_strict_distinct_nodes(self):
        self.audit.return_value = 'DISTINCT_NODE_SNAPSHOT'
        result = report(self.root, require_distinct_nodes=True)
        self.assertEqual(result['status'], 'OFFLINE_CHECKS_PASS')
        self.assertEqual(result['placement_requirement'], 'PASS')
        self.assertEqual(result['data_plane'], 'NOT_VERIFIED')

    def test_integrity_failure_skips_audit(self):
        self.integrity.side_effect = ValueError('untrusted raw detail')
        result = report(self.root)
        self.assertEqual(result['status'], 'NOT_VERIFIED')
        self.assertEqual(result['integrity'], 'NOT_VERIFIED')
        self.assertEqual(result['snapshot'], 'NOT_VERIFIED')
        self.assertIsNone(result['file_count'])
        self.audit.assert_not_called()
        self.assertNotIn('untrusted raw detail', str(result))

    def test_snapshot_failure(self):
        self.audit.side_effect = ValueError('untrusted raw detail')
        result = report(self.root)
        self.assertEqual(result['status'], 'NOT_VERIFIED')
        self.assertEqual(result['integrity'], 'PASS')
        self.assertEqual(result['snapshot'], 'NOT_VERIFIED')
        self.assertNotIn('untrusted raw detail', str(result))

    def test_unknown_placement(self):
        self.audit.return_value = 'unexpected'
        result = report(self.root)
        self.assertEqual(result['status'], 'NOT_VERIFIED')
        self.assertEqual(result['snapshot'], 'NOT_VERIFIED')
