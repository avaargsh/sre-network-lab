"""Check synthetic three-phase teaching records, never live policy or root cause."""

EXPECTED = (('baseline', 'OPEN', 'RESPONSE_OK'),
            ('fault', 'RESTRICTED', 'NO_RESPONSE'),
            ('recovery', 'OPEN', 'RESPONSE_OK'))


def assess(record):
    if (not isinstance(record, dict) or type(record.get('schema_version')) is not int
            or record['schema_version'] != 1 or record.get('kind') != 'synthetic-policy-sequence'):
        return 'NOT_VERIFIED'
    phases = record.get('phases')
    if not isinstance(phases, list) or len(phases) != len(EXPECTED):
        return 'NOT_VERIFIED'
    request = dict(source='fixture-client', destination='fixture-echo',
                   operation='GET /', port=5678)
    for phase, (name, state, probe) in zip(phases, EXPECTED):
        if (not isinstance(phase, dict) or phase.get('phase') != name
                or phase.get('policy_state') != state or phase.get('probe') != probe
                or phase.get('control') != 'RESPONSE_OK'):
            return 'NOT_VERIFIED'
        observed = phase.get('request')
        if (not isinstance(observed, dict) or type(observed.get('port')) is not int
                or observed != request):
            return 'NOT_VERIFIED'
    return 'SYNTHETIC_SEQUENCE_CONSISTENT'
