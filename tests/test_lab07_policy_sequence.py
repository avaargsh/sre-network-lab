"""Synthetic three-phase policy comparison fixtures, not live evidence."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from lab07_policy_sequence import assess


class SequenceTests(unittest.TestCase):
    def setUp(self):
        self.record = {'schema_version': 1, 'kind': 'synthetic-policy-sequence', 'phases': []}
        for name, state, probe in [('baseline', 'OPEN', 'RESPONSE_OK'),
                                   ('fault', 'RESTRICTED', 'NO_RESPONSE'),
                                   ('recovery', 'OPEN', 'RESPONSE_OK')]:
            self.record['phases'].append(dict(phase=name, policy_state=state,
                request=dict(source='fixture-client', destination='fixture-echo',
                             operation='GET /', port=5678),
                probe=probe, control='RESPONSE_OK'))

    def test_complete(self):
        self.assertEqual(assess(self.record), 'SYNTHETIC_SEQUENCE_CONSISTENT')

    def test_reordered(self):
        self.record['phases'].reverse()
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_missing_recovery(self):
        self.record['phases'].pop()
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_control_failed(self):
        self.record['phases'][1]['control'] = 'NO_RESPONSE'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_wrong_failure_category(self):
        for outcome in ('DNS_ERROR', 'HTTP_ERROR', 'UNKNOWN', 'RESPONSE_OK'):
            sample = copy.deepcopy(self.record)
            sample['phases'][1]['probe'] = outcome
            with self.subTest(outcome=outcome):
                self.assertEqual(assess(sample), 'NOT_VERIFIED')

    def test_request_changed(self):
        for key, value in [('source', 'other-client'), ('destination', 'other-echo'),
                           ('operation', 'GET /other'), ('port', 80)]:
            sample = copy.deepcopy(self.record)
            sample['phases'][2]['request'][key] = value
            with self.subTest(key=key):
                self.assertEqual(assess(sample), 'NOT_VERIFIED')

    def test_policy_state_not_restored(self):
        self.record['phases'][2]['policy_state'] = 'RESTRICTED'
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')

    def test_bad_shape(self):
        for record in (None, [], {}, dict(self.record, schema_version=True),
                       dict(self.record, kind='live'), dict(self.record, phases=[None]*3)):
            with self.subTest(record=record):
                self.assertEqual(assess(record), 'NOT_VERIFIED')

    def test_boolean_port(self):
        for phase in self.record['phases']:
            phase['request']['port'] = True
        self.assertEqual(assess(self.record), 'NOT_VERIFIED')
