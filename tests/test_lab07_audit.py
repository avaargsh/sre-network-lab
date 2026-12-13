"""Offline snapshot audit tests using synthetic fixtures."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from lab07_audit import audit

NS = 'sre-lab07-baseline'


class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pods = {'items': [self.pod('lab07-client', 'client', '10.1.0.2'),
                               self.pod('lab07-echo', 'echo', '10.1.0.3')]}
        self.service = {'metadata': {'name': 'lab07-echo', 'namespace': NS},
                        'spec': {'type': 'ClusterIP', 'clusterIP': '10.2.0.1',
                                 'selector': {'app': 'lab07-echo'}, 'ports': [
                                     {'name': 'http', 'port': 80, 'targetPort': 'http', 'protocol': 'TCP'}]}}
        self.slices = {'items': [{'metadata': {'namespace': NS, 'labels': {'kubernetes.io/service-name': 'lab07-echo'}},
                                  'addressType': 'IPv4', 'ports': [{'name': 'http', 'port': 5678, 'protocol': 'TCP'}],
                                  'endpoints': [{'addresses': ['10.1.0.3'], 'conditions': {'ready': True},
                                                 'nodeName': 'worker', 'targetRef': {'kind': 'Pod', 'namespace': NS,
                                                 'name': 'lab07-echo', 'uid': 'echo'}}]}]}
        self.probes = []
        for path, url in [('pod-ip', 'http://10.1.0.3:5678/'), ('cluster-ip', 'http://10.2.0.1:80/'),
                          ('service-dns', 'http://lab07-echo.sre-lab07-baseline.svc.cluster.local:80/')]:
            self.write(path + '.target', url + '\n')
            self.write(path + '.started', '2026-01-01T00:00:00Z\n')
            self.write(path + '.finished', '2026-01-01T00:00:01Z\n')
            self.write(path + '.rc', '0\n')
            self.write(path + '.out', 'sre-lab07-ok\n\n200\n')
            self.probes.append(dict(path=path, exit_code=0, http_status=200, body='sre-lab07-ok'))
        self.write('pod-ip.finished', '2026-01-01T00:00:00Z\n')
        self.write('cluster-ip.finished', '2026-01-01T00:00:00Z\n')
        self.receipt = dict(status='BASELINE_RECEIPTS_CONSISTENT', record=dict(
            schema_version=1, scenario='cilium-policy', phase='baseline', probes=self.probes))
        self.save()

    def pod(self, name, uid, ip):
        return dict(metadata=dict(name=name, namespace=NS, uid=uid, labels={'app': name}),
                    spec=dict(nodeName='worker'), status=dict(podIP=ip, phase='Running',
                    conditions=[dict(type='Ready', status='True')]))

    def write(self, path, content):
        (self.root / path).write_text(content, encoding='utf-8')

    def save(self):
        for path, value in [('pods.json', self.pods), ('service.json', self.service),
                            ('endpointslices.json', self.slices), ('receipt.json', self.receipt)]:
            self.write(path, json.dumps(value))

    def reject(self):
        self.save()
        with self.assertRaises(ValueError):
            audit(self.root)

    def test_valid_same_node(self):
        self.assertEqual(audit(self.root), 'SAME_NODE_SNAPSHOT')

    def test_distinct_nodes(self):
        self.pods['items'][0]['spec']['nodeName'] = 'other-worker'
        self.save()
        self.assertEqual(audit(self.root), 'DISTINCT_NODE_SNAPSHOT')

    def test_duplicate_uid(self):
        self.pods['items'][0]['metadata']['uid'] = 'echo'
        self.reject()

    def test_not_ready(self):
        self.pods['items'][0]['status']['conditions'][0]['status'] = 'False'
        self.reject()

    def test_service_selector(self):
        self.service['spec']['selector'] = {'app': 'other'}
        self.reject()

    def test_endpoint_uid(self):
        self.slices['items'][0]['endpoints'][0]['targetRef']['uid'] = 'other'
        self.reject()

    def test_endpoint_not_ready(self):
        self.slices['items'][0]['endpoints'][0]['conditions']['ready'] = False
        self.reject()

    def test_wrong_target(self):
        self.write('cluster-ip.target', 'http://10.2.0.2:80/\n')
        self.reject()

    def test_reversed_time(self):
        self.write('pod-ip.finished', '2025-01-01T00:00:00Z\n')
        self.reject()

    def test_overlapping_time(self):
        self.write('pod-ip.finished', '2026-01-01T00:00:01Z\n')
        self.reject()

    def test_raw_receipt_disagreement(self):
        self.write('service-dns.rc', '28\n')
        self.reject()

    def test_missing_evidence(self):
        (self.root / 'pod-ip.target').unlink()
        self.reject()

    def test_cli_requires_distinct_nodes(self):
        script = Path(__file__).resolve().parents[1] / 'scripts' / 'lab07_audit.py'
        command = [sys.executable, str(script), str(self.root), '--require-distinct-nodes']
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('NOT_VERIFIED', result.stdout)
        self.assertNotIn('SNAPSHOT_AUDIT_PASS', result.stdout)
        self.pods['items'][0]['spec']['nodeName'] = 'other-worker'
        self.save()
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('SNAPSHOT_AUDIT_PASS: DISTINCT_NODE_SNAPSHOT', result.stdout)

    def test_cli_default_accepts_historical_same_node(self):
        script = Path(__file__).resolve().parents[1] / 'scripts' / 'lab07_audit.py'
        result = subprocess.run([sys.executable, str(script), str(self.root)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('SNAPSHOT_AUDIT_PASS: SAME_NODE_SNAPSHOT', result.stdout)
