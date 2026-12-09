# LAB-07 — Cilium NetworkPolicy 与 Hubble 证据练习

状态：Provider 已验收；本实验为教学与验收设计，尚无真实策略/流记录 E2E。

环境：[独立 Cilium Kind Provider](../../environments/kind/cilium.md)。仅使用专用可回收实验环境和合成业务，不连接生产集群。保留 kube-proxy；不把本实验解释为 kube-proxy replacement 验收。

## 学习目标

- 解释 Kubernetes NetworkPolicy 的 Pod 选择器、Ingress/Egress 与允许规则叠加语义。
- 区分组件 Ready、业务请求结果和数据面观测。
- 根据允许、拒绝、恢复对照排除竞争假设，而非仅凭 Hubble 中出现或缺少某个事件断定根因。

## 课堂实验设计

三个阶段均应使用相同合成业务请求、源与目的工作负载及目标端口。实验前记录版本、模式和实验资源归属；任何前置条件不满足时停止。未来自动化必须在一次性隔离集群执行，具备资源所有权校验、超时及恢复/清理验收。

| 阶段 | 请求预期 | 证据要求 |
| --- | --- | --- |
| Baseline | 允许 | 业务结果、源目的身份、策略快照、有限窗口内的对应转发观测 |
| Fault | 预期拒绝 | 请求结果、策略快照、对应的拒绝判定及观测完整性 |
| Recovery | 恢复允许 | 原请求语义恢复、策略恢复状态、对应转发观测 |

必须记录独立的请求结果；拒绝阶段预期故障不等于任意请求失败。无法关联的记录、空记录、解析异常、观测不可用或事件缺失，应作为独立的未验证状态，而不是自动通过。

## 证据合同（规划）

保留原始结构化流、采集状态、观察时间窗及源目的身份，并使用已合并的 [Evidence Plane](../../docs/network-lab-status.md) 作为离线报告参考。现有报告只支持旧场景，LAB-07 需要显式新增契约及测试，不能伪装成 Calico NetworkPolicy。

- Provider readiness：历史真实安装记录。
- 文件完整性：清单与文件一致性，不是来源真实性。
- 元数据：场景和阶段一致性，不是实际请求的验证。
- 语义：独立请求结果、观察关联与预期判定；尚未实现。

## 课堂复述

为什么 Hubble 无 DROPPED 记录不等于请求一定正常？如果组件 Ready，但应用请求失败，如何分别验证 DNS、Service、策略和应用？为什么恢复请求必须与基线具有相同语义？

参考：[Day 4 教学](../../docs/learning-path/day-04-cilium.md) · [Cilium 安装与验收](../../environments/kind/cilium.md) · [历史 Provider CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48226029232)。
