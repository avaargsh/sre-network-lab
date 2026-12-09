# LAB-07 正常业务基线回执契约（v1）

本契约仅定义合成业务正常访问的离线一致性检查，供后续专用一次性 Kind 实验采集器接入。不是实际 Kubernetes、DNS、Service 或策略 E2E 验收，也不证明回执来源。

`lab07_baseline.assess(record)` 接受 JSON 对象：`schema_version: 1`、`scenario: cilium-policy`、`phase: baseline`、`probes`。三个 probe 分别使用 `path: pod-ip / cluster-ip / service-dns`，每条需要整数 `exit_code: 0`、整数 `http_status: 200`、完全相等的 `body: sre-lab07-ok`。三个 path 各出现一次；缺失、重复、非预期路径、类型错误或请求结果不符合契约，均为 `NOT_VERIFIED`。调用方负责从合成服务真实采集结果，不能用预置值替代采集。

成功仅返回 `BASELINE_RECEIPTS_CONSISTENT`；不验证目标地址、客户端与后端身份、请求时序、证据哈希、真实性或 Hubble 关联。将来采集器应保存这些独立证据，并记录实际连接模式与清理结果；尚未实现，不计入真实 E2E。

本阶段不连接集群、不修改资源、不执行网络请求。专项回归：

```bash
python3 -m unittest discover -s tests -p 'test_lab07_baseline.py' -v
```
