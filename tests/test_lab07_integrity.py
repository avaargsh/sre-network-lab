"""Offline integrity checks for the flat LAB-07 baseline directory."""
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'verify_lab07_integrity.py'


class Lab07IntegrityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        names = ['pods.json', 'service.json', 'endpointslices.json', 'receipt.json']
        names += [f'{path}.{suffix}' for path in ('pod-ip', 'cluster-ip', 'service-dns')
                  for suffix in ('target', 'started', 'finished', 'rc', 'out', 'err')]
        for name in names:
            (self.root / name).write_bytes(b'fixture\n')
        self.seal()

    def seal(self):
        lines = [f'{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.name}\n'
                 for p in sorted(self.root.iterdir()) if p.name != 'SHA256SUMS']
        (self.root / 'SHA256SUMS').write_text(''.join(lines), encoding='ascii')

    def check(self, success):
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.root)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0 if success else 1, r.stderr)
        self.assertIn('LAB07_INTEGRITY_PASS' if success else 'NOT_VERIFIED', r.stdout + r.stderr)

    def test_complete(self):
        self.check(True)

    def test_missing_required_resealed(self):
        (self.root / 'service-dns.err').unlink()
        self.seal()
        self.check(False)

    def test_changed_response(self):
        (self.root / 'pod-ip.out').write_bytes(b'changed')
        self.check(False)

    def test_uncovered_file(self):
        (self.root / 'extra.txt').touch()
        self.check(False)

    def test_duplicate_entry(self):
        p = self.root / 'SHA256SUMS'
        text = p.read_text()
        p.write_text(text + text.splitlines()[0] + '\n')
        self.check(False)

    def test_missing_manifest(self):
        (self.root / 'SHA256SUMS').unlink()
        self.check(False)

    def test_symlink(self):
        p = self.root / 'pod-ip.err'
        p.unlink()
        p.symlink_to(self.root / 'cluster-ip.err')
        self.check(False)

    def test_extra_sealed_file(self):
        (self.root / 'extra.txt').touch()
        self.seal()
        self.check(True)

    def test_legacy_contract_still_rejects_lab07(self):
        r = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'verify_lab_integrity.py'), str(self.root)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn('NOT_VERIFIED', r.stderr)
