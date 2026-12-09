"""Combine independent static LAB-07 checks without asserting live success."""
import argparse
import json
from pathlib import Path

from lab07_audit import audit
from verify_lab07_integrity import REQUIRED, verify


def report(root, require_distinct_nodes=False):
    result = dict(schema_version=1, scenario='cilium-policy', phase='baseline',
                  status='NOT_VERIFIED', integrity='NOT_VERIFIED', snapshot='NOT_VERIFIED',
                  file_count=None, placement='NOT_VERIFIED',
                  require_distinct_nodes=require_distinct_nodes,
                  placement_requirement='NOT_VERIFIED' if require_distinct_nodes else 'NOT_REQUIRED',
                  authenticity='NOT_VERIFIED', data_plane='NOT_VERIFIED',
                  policy='NOT_VERIFIED', flows='NOT_VERIFIED', recovery='NOT_VERIFIED')
    try:
        count = verify(root, required=REQUIRED)
    except (OSError, ValueError):
        return result
    result.update(integrity='PASS', file_count=count)
    try:
        placement = audit(root)
    except (OSError, ValueError):
        return result
    if placement not in ('SAME_NODE_SNAPSHOT', 'DISTINCT_NODE_SNAPSHOT'):
        return result
    result.update(snapshot='PASS', placement=placement)
    if require_distinct_nodes:
        if placement != 'DISTINCT_NODE_SNAPSHOT':
            return result
        result['placement_requirement'] = 'PASS'
    result['status'] = 'OFFLINE_CHECKS_PASS'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--require-distinct-nodes', action='store_true')
    args = parser.parse_args()
    result = report(args.directory, require_distinct_nodes=args.require_distinct_nodes)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result['status'] == 'OFFLINE_CHECKS_PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
