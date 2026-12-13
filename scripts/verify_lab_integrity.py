#!/usr/bin/env python3
"""Validate a flat legacy collector phase manifest offline, not evidence authenticity."""
import argparse
import hashlib
import re
import sys
from pathlib import Path

REQUIRED = {'phase-status.json', 'command-status.tsv', 'lab-probe.out', 'lab-probe.err'}
ENTRY = re.compile(r'([0-9a-f]{64})  \./([A-Za-z0-9][A-Za-z0-9_.-]*)')


def digest(path):
    checksum = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            checksum.update(chunk)
    return checksum.hexdigest()


def verify(phase, required=REQUIRED):
    if phase.is_symlink() or not phase.is_dir():
        raise ValueError('expected a real phase directory')
    files = {}
    for path in phase.iterdir():
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'unsupported phase entry: {path.name}')
        files[path.name] = path
    if 'SHA256SUMS' not in files:
        raise ValueError('missing SHA256SUMS')
    manifest = files.pop('SHA256SUMS')
    if not required <= files.keys():
        raise ValueError('missing required collector files')
    entries = {}
    with manifest.open(encoding='ascii') as stream:
        for line in stream:
            match = ENTRY.fullmatch(line.rstrip('\n'))
            if match is None:
                raise ValueError('invalid manifest entry')
            checksum, name = match.groups()
            if name in entries:
                raise ValueError(f'duplicate manifest entry: {name}')
            entries[name] = checksum
    if entries.keys() != files.keys():
        raise ValueError('manifest and actual file set differ')
    for name, path in files.items():
        if digest(path) != entries[name]:
            raise ValueError(f'hash mismatch: {name}')
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase_directory', type=Path)
    args = parser.parse_args()
    try:
        count = verify(args.phase_directory)
    except (OSError, ValueError) as exc:
        print(f'NOT_VERIFIED: {exc}', file=sys.stderr)
        return 1
    print(f'INTEGRITY_PASS: {count} files; authenticity, metadata and data plane NOT_VERIFIED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
