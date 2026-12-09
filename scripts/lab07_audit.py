"""Audit saved LAB-07 baseline snapshots offline; no live or provenance claims."""
import argparse
import ipaddress
import json
import re
from datetime import datetime
from pathlib import Path

from lab07_baseline import assess
from lab07_receipts import PATHS, decode

NS = 'sre-lab07-baseline'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def ipv4(value):
    require(isinstance(value, str), 'missing IP address')
    return str(ipaddress.IPv4Address(value))


def timestamp(value):
    require(re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value), 'invalid UTC timestamp')
    return datetime.strptime(value, '%Y-%m-%dT%H:%M:%SZ')


def audit(root):
    def read(name):
        path = root / name
        require(path.is_file() and not path.is_symlink(), 'missing or unsupported evidence file')
        return path.read_bytes()

    def obj(name):
        return json.loads(read(name))

    def line(name):
        return read(name).decode('ascii').removesuffix('\n')

    try:
        require(root.is_dir() and not root.is_symlink(), 'expected static evidence directory')
        pods = obj('pods.json')['items']
        require(isinstance(pods, list) and len(pods) == 2, 'expected exactly two Pods')
        identities = {}
        for pod in pods:
            meta, spec, status = pod['metadata'], pod['spec'], pod['status']
            name = meta['name']
            require(name in ('lab07-client', 'lab07-echo') and name not in identities
                    and meta['namespace'] == NS and meta['labels']['app'] == name
                    and meta.get('deletionTimestamp') is None and nonempty(meta['uid'])
                    and nonempty(spec['nodeName']) and status['phase'] == 'Running'
                    and any(c['type'] == 'Ready' and c['status'] == 'True' for c in status['conditions']),
                    'unexpected Pod identity or readiness')
            identities[name] = (meta['uid'], spec['nodeName'], ipv4(status['podIP']))
        client, echo = identities['lab07-client'], identities['lab07-echo']
        require(client[0] != echo[0] and client[2] != echo[2], 'duplicate Pod identity')
        svc = obj('service.json')
        meta, spec = svc['metadata'], svc['spec']
        require(meta['namespace'] == NS and meta['name'] == 'lab07-echo'
                and spec['type'] == 'ClusterIP' and spec['selector'] == {'app': 'lab07-echo'}
                and spec['ports'] == [{'name': 'http', 'port': 80, 'targetPort': 'http', 'protocol': 'TCP'}],
                'unexpected Service contract')
        vip = ipv4(spec['clusterIP'])
        require(vip not in (client[2], echo[2]), 'Service VIP equals Pod address')
        slices = obj('endpointslices.json')['items']
        require(isinstance(slices, list) and len(slices) == 1, 'expected one EndpointSlice')
        item = slices[0]
        require(item['metadata']['namespace'] == NS
                and item['metadata']['labels']['kubernetes.io/service-name'] == 'lab07-echo'
                and item['addressType'] == 'IPv4'
                and item['ports'] == [{'name': 'http', 'port': 5678, 'protocol': 'TCP'}]
                and len(item['endpoints']) == 1, 'unexpected EndpointSlice contract')
        endpoint = item['endpoints'][0]
        target = endpoint['targetRef']
        require(endpoint['addresses'] == [echo[2]] and endpoint['nodeName'] == echo[1]
                and endpoint['conditions']['ready'] is True
                and endpoint['conditions'].get('terminating') is not True
                and target['kind'] == 'Pod' and target['namespace'] == NS
                and target['name'] == 'lab07-echo' and target['uid'] == echo[0],
                'EndpointSlice disagrees with backend snapshot')
        urls = (f'http://{echo[2]}:5678/', f'http://{vip}:80/',
                f'http://lab07-echo.{NS}.svc.cluster.local:80/')
        previous = None
        probes = []
        for path, url in zip(PATHS, urls):
            require(line(path + '.target') == url, 'request target mismatch')
            start, end = timestamp(line(path + '.started')), timestamp(line(path + '.finished'))
            require(start <= end and (previous is None or previous <= start), 'request chronology mismatch')
            previous = end
            code = line(path + '.rc')
            require(re.fullmatch('[0-9]{1,3}', code) and int(code) <= 255, 'invalid exit code')
            probes.append(decode(path, int(code), read(path + '.out')))
        record = dict(schema_version=1, scenario='cilium-policy', phase='baseline', probes=probes)
        status = assess(record)
        require(status == 'BASELINE_RECEIPTS_CONSISTENT'
                and obj('receipt.json') == dict(status=status, record=record), 'raw receipt mismatch')
    except (OSError, KeyError, TypeError, IndexError, UnicodeError) as exc:
        raise ValueError('missing or malformed evidence') from exc
    return 'SAME_NODE_SNAPSHOT' if client[1] == echo[1] else 'DISTINCT_NODE_SNAPSHOT'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--require-distinct-nodes', action='store_true')
    args = parser.parse_args()
    try:
        placement = audit(args.directory)
        require(not args.require_distinct_nodes or placement == 'DISTINCT_NODE_SNAPSHOT',
                'distinct node snapshot required')
    except ValueError:
        print('NOT_VERIFIED: baseline snapshot audit failed')
        return 1
    print(f'SNAPSHOT_AUDIT_PASS: {placement}; authenticity, live path, hashes, policy, flows and recovery NOT_VERIFIED')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
