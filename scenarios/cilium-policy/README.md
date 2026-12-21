# LAB-07 — Cilium NetworkPolicy 与 Hubble 证据练习

状态：Provider、Local Observer、Relay 聚合健康已通过历史验收（[真实 Kind CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48239018192)）；不同 Worker 正常业务 PodIP、ClusterIP、Service DNS、快照审计和 22 文件 SHA256 已通过 [跨 Worker CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48283954777)，详见 [回执契约](baseline-receipt.md) 与 [离线报告](baseline-report.md)。本实验尚无真实策略/流记录 E2E。聚合计数本身不证明逐节点身份、流覆盖、请求结果或恢复。

环境：[独立 Cilium Kind Provider](../../environments/kind/cilium.md)。仅使用专用可回收实验环境和合成业务，不连接生产集群。保留 kube-proxy；不把本实验解释为 kube-proxy replacement 验收。

## 学习目标

- 解释 Kubernetes NetworkPolicy 的 Pod 选择器、Ingress/Egress 与允许规则叠加语义。
- 区分组件 Ready、业务请求结果和数据面观测。
- 根据允许、拒绝、恢复对照排除竞争假设，而非仅凭 Hubble 中出现或缺少某个事件断定根因。

## 课堂实验设计

真实策略实验尚未实施，下一阶段的前置条件、对照及停止条件见 [验收设计](policy-acceptance.md)。

三个阶段均应使用相同合成业务请求、源与目的工作负载及目标端口。实验前记录版本、模式和实验资源归属；任何前置条件不满足时停止。未来自动化必须在一次性隔离集群执行，具备资源所有权校验、超时及恢复/清理验收。

| 阶段 | 请求预期 | 证据要求 |
| --- | --- | --- |
| Baseline | 允许 | 业务结果、源目的身份、策略快照、有限窗口内的对应转发观测 |
| Fault | 预期拒绝 | 请求结果、策略快照、对应的拒绝判定及观测完整性 |
| Recovery | 恢复允许 | 原请求语义恢复、策略恢复状态、对应转发观测 |

必须记录独立的请求结果；拒绝阶段预期故障不等于任意请求失败。无法关联的记录、空记录、解析异常、观测不可用或事件缺失，应作为独立的未验证状态，而不是自动通过。

## 证据合同（规划）

保留原始结构化流、采集状态、观察时间窗及源目的身份，并使用已合并的 [Evidence Plane](../../docs/network-lab-status.md) 作为离线报告参考。通用旧场景报告不支持 LAB-07；已合并的 LAB-07 专用报告仅覆盖正常业务基线，策略和恢复需要独立契约及测试。

- Provider readiness：历史真实安装记录。
- 文件完整性：清单与文件一致性，不是来源真实性。
- 元数据：场景和阶段一致性，不是实际请求的验证。
- 语义：独立请求结果、观察关联与预期判定；尚未实现。

## 课堂复述

为什么 Hubble 无 DROPPED 记录不等于请求一定正常？如果组件 Ready，但应用请求失败，如何分别验证 DNS、Service、策略和应用？为什么恢复请求必须与基线具有相同语义？

参考：[Day 4 教学](../../docs/learning-path/day-04-cilium.md) · [Cilium 安装与验收](../../environments/kind/cilium.md) · [历史 Provider CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48226029232)。

## 合成观测离线练习（v1）

新增 `scripts/lab07_observation.py`，只接收人工构造的归一化教学记录，不解析真实 Hubble API，也不连接集群。字段为 schema_version、phase、probe、observation、loss、verdicts。三个阶段要求预期请求结果与非空、无矛盾的合成 verdict 一致；未知或报告丢失、不可用、缺失、异常输入均返回 NOT_VERIFIED。SYNTHETIC_CONSISTENT 仅代表合成记录内部一致，不证明事件与真实请求关联，也不证明无丢包或策略恢复。

专项测试：`python3 -m unittest discover -s tests -p 'test_lab07_observation.py' -v`。实际流记录解析及独立关联验证仍待实现。

## Hubble Observer JSONL 结构摘要（离线预览）

`scripts/hubble_envelope.py` 提供 `summarize(lines)`，仅统计已保存的 JSONL 中 `flow`、`lost_events` 与 `node_status` 三种 Observer 外层记录。按照 [Observer 协议](https://docs.cilium.io/en/stable/_api/v1/observer/README/#getflowsresponse) 区分数据与通知；当前只支持原型字段名，不保证所有 CLI 序列化模式兼容。

`PARSED` 表示外层结构可解析，`EMPTY` 表示没有输入，`INVALID` 表示存在非法记录。丢失通知存在时标为 `REPORTED`，否则保留 `UNKNOWN`；不从缺少通知推导无丢失。摘要不输出源地址、Pod 名或原始日志，也不会给出真实请求关联、策略或恢复结论，`data_plane` 始终为 `NOT_VERIFIED`。仅使用经审查的实验样本；当前专项测试为合成结构样本，尚未验收真实 Hubble 导出兼容性。

运行专项测试：`python3 -m unittest discover -s tests -p 'test_hubble_envelope.py' -v`。

### 离线命令行入口

对已保存、经审查的实验 JSONL 文件运行：

```bash
python3 scripts/hubble_envelope.py flows.jsonl --diagnostics diagnostics.jsonl
```

`--diagnostics` 可省略。Cilium v1.20.5 的 Hubble 打印器在 JSONPB 模式下将部分节点状态通知写入 stderr，不能假设 stdout 包含全部诊断。参考 [固定版本打印器源码](https://github.com/cilium/cilium/blob/v1.20.5/hubble/pkg/printer/printer.go)。输入应为保存的 JSONL 记录，而非混杂的任意终端日志；混杂或非法记录返回 INVALID。两个文件的记录计数汇总，不保留跨流顺序。文件无法读取或编码非法时返回 UNREADABLE，避免将部分结果当完整摘要。

退出码 0 仅表示非空外层结构可解析；即使有丢失通知也不代表数据面通过。EMPTY、INVALID、UNREADABLE 返回 1；`data_plane` 始终为 NOT_VERIFIED，缺少丢失通知始终不能证明无丢失。CLI 不修改文件，也不输出原始标识。测试：`python3 -m unittest discover -s tests -p 'test_hubble_envelope_cli.py' -v`。

### 固定版本格式回归

新增 `tests/test_hubble_upstream_contract.py`，依据 Cilium v1.20.5 [打印器测试](https://github.com/cilium/cilium/blob/v1.20.5/hubble/pkg/printer/printer_test.go)（blob `0e904d041a695e47e295974f58c6a5eca06aa7b6`）独立构造精简合成样本，验证 JSONPB 包装流及 trace 字段、独立丢失通知和 Legacy 无包装格式拒绝。使用 `python3 -m unittest discover -s tests -p 'test_hubble_upstream_contract.py' -v` 执行。此回归仅验证外层格式契约，不包含真实采集文件或完整上游样本，不验证请求关联、事件完整性或数据面行为。

## 15 分钟离线课堂练习（无需 Kubernetes）

以下三个文件均为人工合成教学记录，不是真实抓包或故障证据。请在仓库根目录执行，先预测输出，再运行 CLI 比较。

```bash
python3 scripts/hubble_envelope.py scenarios/cilium-policy/samples/flows.jsonl
python3 scripts/hubble_envelope.py scenarios/cilium-policy/samples/flows.jsonl --diagnostics scenarios/cilium-policy/samples/diagnostics.jsonl
python3 scripts/hubble_envelope.py scenarios/cilium-policy/samples/mixed-invalid.jsonl
```

| 练习 | 预期结果 | 思考题 |
| --- | --- | --- |
| 仅流文件 | 2 条流，PARSED，loss UNKNOWN，退出码 0 | 为什么不能证明没有丢失？ |
| 加入诊断 | 2 条流、1 条节点状态、1 条丢失通知，loss REPORTED，退出码 0 | 为什么通知条数不等于丢失事件总数？ |
| 混合非法输入 | 1 条流、1 条非法记录，INVALID，退出码 1 | 为什么有合法流仍不能认为整个输入可用？ |

三组结果均为 data_plane=NOT_VERIFIED。课堂复述：我先区分记录结构和实际业务结果，再核对诊断流中的观测限制。结构解析成功只证明输入可读，不能证明策略生效、根因或恢复。提交一段 90 秒口述 RCA，明确缺少哪类独立证据。不要把本练习当成真实 E2E。

自动化验证：`python3 -m unittest discover -s tests -p 'test_lab07_classroom.py' -v`。
