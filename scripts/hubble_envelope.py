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
