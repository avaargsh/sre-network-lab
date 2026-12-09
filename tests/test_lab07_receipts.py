"""Synthetic output fixtures for LAB-07 receipt decoding."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from lab07_receipts import decode


class ReceiptTests(unittest.TestCase):
    def test_http_echo_body(self):
        self.assertEqual(decode('pod-ip', 0, b'sre-lab07-ok\n\n200\n'),
                         dict(path='pod-ip', exit_code=0, http_status=200,
                              body='sre-lab07-ok'))

    def test_body_without_newline(self):
        self.assertEqual(decode('cluster-ip', 0, b'sre-lab07-ok\n200\n')['body'],
                         'sre-lab07-ok')

    def test_extra_newline_is_preserved(self):
        self.assertEqual(decode('service-dns', 0, b'sre-lab07-ok\n\n\n200\n')['body'],
                         'sre-lab07-ok\n')

    def test_http_error_not_success(self):
        self.assertEqual(decode('pod-ip', 0, b'error\n503\n')['http_status'], 503)

    def test_failed_command(self):
        self.assertEqual(decode('pod-ip', 28, b'\n000\n')['exit_code'], 28)

    def test_malformed_receipt(self):
        for output in (b'', b'body\n200', b'body\n20\n', b'body\nabc\n',
                       b'body\n200\nextra', b'\xff\n200\n'):
            with self.subTest(output=output), self.assertRaises(ValueError):
                decode('pod-ip', 0, output)
