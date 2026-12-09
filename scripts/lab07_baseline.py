"""Check offline positive baseline receipts, not their provenance or data plane."""

PATHS = {'pod-ip', 'cluster-ip', 'service-dns'}


def assess(record):
    if (not isinstance(record, dict) or type(record.get('schema_version')) is not int
            or record['schema_version'] != 1 or record.get('scenario') != 'cilium-policy'
            or record.get('phase') != 'baseline'):
        return 'NOT_VERIFIED'
    probes = record.get('probes')
    if not isinstance(probes, list) or len(probes) != len(PATHS):
        return 'NOT_VERIFIED'
    seen = set()
    for probe in probes:
        if not isinstance(probe, dict):
            return 'NOT_VERIFIED'
        path = probe.get('path')
        if (not isinstance(path, str) or path not in PATHS or path in seen
                or type(probe.get('exit_code')) is not int or probe['exit_code'] != 0
                or type(probe.get('http_status')) is not int or probe['http_status'] != 200
                or probe.get('body') != 'sre-lab07-ok'):
            return 'NOT_VERIFIED'
        seen.add(path)
    return 'BASELINE_RECEIPTS_CONSISTENT'
