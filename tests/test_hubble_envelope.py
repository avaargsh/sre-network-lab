import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from hubble_envelope import summarize


class EnvelopeTests(unittest.TestCase):
    def test_flow(self):
        r = summarize(['{"flow":{"verdict":"FORWARDED"}}'])
        self.assertEqual(r['flow_records'], 1)
        self.assertEqual(r['loss_status'], 'UNKNOWN')
        self.assertEqual(r['data_plane'], 'NOT_VERIFIED')

    def test_loss_notice(self):
        r = summarize(['{"lost_events":{}}'])
        self.assertEqual(r['loss_notices'], 1)
        self.assertEqual(r['loss_status'], 'REPORTED')

    def test_node_status(self):
        r = summarize(['{"node_status":{}}'])
        self.assertEqual(r['node_status_records'], 1)
        self.assertEqual(r['flow_records'], 0)

    def test_empty(self):
        self.assertEqual(summarize([])['input_status'], 'EMPTY')

    def test_invalid(self):
        r = summarize(['{', '[]', '{"flow":null}', '{}'])
        self.assertEqual(r['invalid_records'], 4)
        self.assertEqual(r['input_status'], 'INVALID')

    def test_multiple_variants(self):
        r = summarize(['{"flow":{},"lost_events":{}}'])
        self.assertEqual(r['invalid_records'], 1)
        self.assertEqual(r['loss_status'], 'UNKNOWN')

    def test_duplicate_keys(self):
        self.assertEqual(summarize(['{"flow":{},"flow":{}}'])['invalid_records'], 1)

    def test_does_not_echo_raw_fields(self):
        r = summarize(['{"flow":{"source":{"pod_name":"private-example"}}}'])
        self.assertNotIn('private-example', str(r))
