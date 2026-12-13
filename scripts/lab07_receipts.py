"""Decode saved synthetic curl output; do not execute requests or certify provenance."""
import argparse
import json
import re
from pathlib import Path

from lab07_baseline import assess

PATHS = ('pod-ip', 'cluster-ip', 'service-dns')


def decode(path, code, output):
    try:
        raw = output.decode('utf-8')
    except UnicodeError as exc:
        raise ValueError('invalid response encoding') from exc
    if not raw.endswith('\n'):
        raise ValueError('missing status terminator')
    body, sep, status = raw[:-1].rpartition('\n')
    if not sep or not re.fullmatch('[0-9]{3}', status):
        raise ValueError('missing HTTP status trailer')
    # http-echo appends one LF; preserve all other whitespace.
    if body.endswith('\n'):
        body = body[:-1]
    return dict(path=path, exit_code=code, http_status=int(status), body=body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    record = dict(schema_version=1, scenario='cilium-policy', phase='baseline', probes=[])
    try:
        for path in PATHS:
            code = (args.directory / (path + '.rc')).read_text(encoding='ascii').strip()
            if not re.fullmatch('[0-9]{1,3}', code) or int(code) > 255:
                raise ValueError('invalid command exit code')
            record['probes'].append(decode(path, int(code),
                                           (args.directory / (path + '.out')).read_bytes()))
        status = assess(record)
    except (OSError, ValueError):
        status = 'NOT_VERIFIED'
    print(json.dumps(dict(status=status, record=record), sort_keys=True))
    return 0 if status == 'BASELINE_RECEIPTS_CONSISTENT' else 1


if __name__ == '__main__':
    raise SystemExit(main())
