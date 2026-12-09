import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'verify_lab_integrity.py'


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.phase = Path(self.temp.name) / 'baseline'
        self.phase.mkdir()
        for name in ('phase-status.json', 'command-status.tsv', 'lab-probe.out', 'lab-probe.err'):
            (self.phase / name).write_bytes(b'fixture\n')
        self.seal()

    def seal(self):
        lines = [f'{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.name}\n'
                 for p in sorted(self.phase.iterdir()) if p.name != 'SHA256SUMS']
        (self.phase / 'SHA256SUMS').write_text(''.join(lines), encoding='ascii')

    def check(self, ok):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.phase)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        self.assertIn('INTEGRITY_PASS' if ok else 'NOT_VERIFIED', result.stdout + result.stderr)

    def test_complete_manifest(self):
        self.check(True)

    def test_tampered_file(self):
        (self.phase / 'lab-probe.out').write_bytes(b'changed')
        self.check(False)

    def test_missing_file(self):
        (self.phase / 'lab-probe.err').unlink()
        self.check(False)

    def test_missing_required_even_if_resealed(self):
        (self.phase / 'command-status.tsv').unlink()
        self.seal()
        self.check(False)

    def test_extra_unhashed_file(self):
        (self.phase / 'extra.out').touch()
        self.check(False)

    def test_duplicate_entry(self):
        manifest = self.phase / 'SHA256SUMS'
        content = manifest.read_text()
        manifest.write_text(content + content.splitlines()[0] + '\n')
        self.check(False)

    def test_malformed_manifest(self):
        (self.phase / 'SHA256SUMS').write_text('not a checksum\n')
        self.check(False)

    def test_nested_directory(self):
        (self.phase / 'nested').mkdir()
        self.check(False)

    def test_symlink(self):
        path = self.phase / 'lab-probe.out'
        path.unlink()
        path.symlink_to(self.phase / 'lab-probe.err')
        self.check(False)

    def test_missing_manifest(self):
        (self.phase / 'SHA256SUMS').unlink()
        self.check(False)

    def test_manifest_symlink(self):
        manifest = self.phase / 'SHA256SUMS'
        saved = self.phase.parent / 'saved'
        manifest.rename(saved)
        manifest.symlink_to(saved)
        self.check(False)
