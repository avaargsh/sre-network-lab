"""Summarize saved observer JSON lines without making data-plane claims."""
import json


VARIANTS = {'flow': 'flow_records', 'lost_events': 'loss_notices',
            'node_status': 'node_status_records'}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError('invalid JSON constant')


def summarize(lines):
    result = dict(schema_version=1, flow_records=0, loss_notices=0,
                  node_status_records=0, invalid_records=0,
                  input_status='EMPTY', loss_status='UNKNOWN',
                  data_plane='NOT_VERIFIED')
    for line in lines:
        try:
            record = json.loads(line, object_pairs_hook=unique_object,
                                parse_constant=reject_constant)
            if not isinstance(record, dict):
                raise ValueError('expected object')
            variants = [key for key in VARIANTS if key in record]
            if len(variants) != 1 or not isinstance(record[variants[0]], dict):
                raise ValueError('expected one supported observer envelope')
        except (ValueError, TypeError, RecursionError):
            result['invalid_records'] += 1
            continue
        result[VARIANTS[variants[0]]] += 1
    if result['invalid_records']:
        result['input_status'] = 'INVALID'
    elif any(result[key] for key in VARIANTS.values()):
        result['input_status'] = 'PARSED'
    if result['loss_notices']:
        result['loss_status'] = 'REPORTED'
    return result


def main():
    import argparse
    from contextlib import ExitStack
    from itertools import chain
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('flows', type=Path, help='saved Observer JSONL file')
    parser.add_argument('--diagnostics', type=Path, help='optional separate JSONL diagnostics')
    args = parser.parse_args()
    paths = [args.flows] + ([args.diagnostics] if args.diagnostics is not None else [])
    try:
        with ExitStack() as stack:
            streams = []
            for path in paths:
                if not path.is_file():
                    raise OSError('expected regular input file')
                streams.append(stack.enter_context(path.open(encoding='utf-8')))
            result = summarize(chain.from_iterable(streams))
    except (OSError, UnicodeError):
        result = summarize([])
        result['input_status'] = 'UNREADABLE'
    result['diagnostics_supplied'] = args.diagnostics is not None
    print(json.dumps(result, indent=2))
    return 0 if result['input_status'] == 'PARSED' else 1


if __name__ == '__main__':
    raise SystemExit(main())
