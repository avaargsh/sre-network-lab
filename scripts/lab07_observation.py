"""Assess normalized synthetic classroom records; never verify live Hubble flows."""


def assess(record):
    if not isinstance(record, dict) or type(record.get('schema_version')) is not int:
        return 'NOT_VERIFIED'
    if record['schema_version'] != 1:
        return 'NOT_VERIFIED'
    phase = record.get('phase')
    if phase not in ('baseline', 'fault', 'recovery'):
        return 'NOT_VERIFIED'
    if record.get('observation') != 'AVAILABLE' or record.get('loss') != 'NONE_REPORTED':
        return 'NOT_VERIFIED'
    probe, verdict = ('DENIED', 'DROPPED') if phase == 'fault' else ('ALLOWED', 'FORWARDED')
    verdicts = record.get('verdicts')
    if (record.get('probe') != probe or not isinstance(verdicts, list)
            or not verdicts or any(value != verdict for value in verdicts)):
        return 'NOT_VERIFIED'
    return 'SYNTHETIC_CONSISTENT'
