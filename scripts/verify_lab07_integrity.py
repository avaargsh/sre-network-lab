"""Check static LAB-07 baseline hashes; never certify evidence provenance."""
import argparse
import sys
from pathlib import Path

from verify_lab_integrity import verify

REQUIRED = frozenset({'pods.json', 'service.json', 'endpointslices.json', 'receipt.json'} | {
    f'{path}.{suffix}' for path in ('pod-ip', 'cluster-ip', 'service-dns')
    for suffix in ('target', 'started', 'finished', 'rc', 'out', 'err')
})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        count = verify(args.directory, required=REQUIRED)
    except (OSError, ValueError) as exc:
        print(f'NOT_VERIFIED: {exc}', file=sys.stderr)
        return 1
    print(f'LAB07_INTEGRITY_PASS: {count} files; authenticity, semantics and live path NOT_VERIFIED')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
