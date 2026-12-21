# 网络实验状态与验收契约（P0）

本页是网络实验的状态索引，不是新的 E2E 验收报告。历史记录只证明所述环境、版本与场景；当前提交的验收结果须以对应运行记录和证据附件为准。

## 场景状态矩阵

| 编号 | 场景与环境 | 当前记录 | 历史证据 / 实验入口 | 尚未证明 |
| --- | --- | --- | --- | --- |
| LAB-01 | DNS / 默认 Kind | 历史真实 E2E | [Kind 验收](verification/2026-11-21-kind-e2e.md) · [实验](../scenarios/dns/) | 跨节点 CNI、其他 DNS 故障 |
| LAB-02 | Service / 默认 Kind | 历史真实 E2E | [Kind 验收](verification/2026-11-21-kind-e2e.md) · [实验](../scenarios/service/) | Cilium replacement、其他代理模式 |
| LAB-03A | Calico VXLAN / 不同 Worker | 历史真实 E2E | [VXLAN 验收](verification/2026-11-21-cross-node-vxlan-e2e.md) · [实验](../scenarios/mtu/) | 独立 VM Underlay |
| LAB-03B | ICMP PMTU / 三隔离 NetNS | 历史真实 E2E | [PMTU 验收](verification/2026-11-21-pmtu-netns-e2e.md) · [实验](../scenarios/mtu/pmtu.md) | 跨独立 VM TCP 业务 |
| LAB-03C | TCP PMTU/MSS / 隔离 Linux Runner | 历史真实 E2E | [TCP 验收](verification/2026-11-21-tcp-pmtu-mss-e2e.md) · [实验](../scenarios/mtu/tcp.md) | 跨独立 VM TCP 业务 |
| LAB-03D | 三独立 VM Underlay | 实现存在；真实 E2E 未验证 | [手册](../environments/vm/lab03d.md) | 四点 PCAP、真实故障恢复、watchdog 实测 |
| LAB-04 | Calico Policy / 同 Worker 应用 Pod | 历史真实 E2E | [策略验收](verification/2026-11-21-calico-policy-e2e.md) · [实验](../scenarios/network-policy/) | 跨节点策略、Cilium |
| LAB-05 | Envoy 503 | 设计说明 | [实验设计](../scenarios/envoy-503/) | 独立自动化、实际响应标志与恢复 |
| LAB-06 | Istio mTLS | 设计说明 | [实验设计](../scenarios/istio-mtls/) | 实际身份/TLS、恢复 |
| LAB-07 | Cilium / Hubble | Provider、Local Observer、Relay 聚合健康、不同 Worker 正常业务三路径、快照审计及 SHA256 历史验收通过；离线报告器已合并 | [独立环境](../environments/kind/cilium.md) · [实验](../scenarios/cilium-policy/) · [Provider/Relay CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48239018192) · [跨 Worker CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48283954777) · [离线报告](../scenarios/cilium-policy/baseline-report.md) · [离线课堂 CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48229273585) | 具体底层路径、策略、流采集与请求关联、恢复 |

保留 LAB-05/06 原编号；新增 Cilium 实验不得占用已有编号。所有状态更新需指向可核验的实现或报告，不以教学笔记、mock、组件 Ready 或 CI 配置文件代替数据面验收。

## 分层排查 checklist

以具体失败请求为起点，根据症状选择层次；并非所有请求都必须经过 DNS、Service 或 Mesh。

| 层次 | 问题 | 最低证据 |
| --- | --- | --- |
| 应用与目标 | 请求类型、源/目的、时间与预期结果是否明确？ | 应用输出、请求标识、目标地址 |
| Pod / Linux | 目标 Pod 是否 Ready；直接 PodIP、接口、路由是否符合预期？ | Pod 状态、直接请求结果、适当的只读网络观测 |
| Service | VIP、端口与 EndpointSlice 是否一致？ | Service/EndpointSlice 快照与 PodIP/VIP 对照 |
| DNS | 是否只有名字解析失败？ | 实际解析结果、返回状态与直接地址对照 |
| Policy / CNI | 生效 CNI、身份与策略是否匹配？ | 配置、实际允许/拒绝结果、可用的流记录 |
| Underlay / eBPF | 真实路径、封装、MTU 与观测点是否匹配？ | 模式、接口和路径证据；同一请求关联的观测 |
| Mesh / L7 | 是 HTTP、上游可用性、身份还是握手问题？ | 代理配置、应用结果、相应日志或指标 |
| 恢复 | 原请求是否恢复；必要的负向控制是否仍成立？ | 相同请求语义、恢复后配置及独立断言 |

## 实验生命周期（拟统一，不改变现有入口）

setup → baseline → inject → fault → restore → verify → cleanup。

- setup 前检查隔离环境与实验资源归属；变更操作需显式授权。未满足前置条件时停止，不访问生产环境。
- baseline、fault、recovery 对同一实验 RUN_ID 保留证据；fault 阶段 PASS 表示观察到预期故障，而不是请求成功。
- restore 与 cleanup 的结果分别记录；恢复失败或证据不完整不得报告完整闭环成功。
- 保留现有脚本参数、证据路径与字段。各场景原有阶段名称可以映射到统一语义，不要求重写历史附件。
- 新增证据字段须先定义版本及向后兼容策略；采集器与独立校验器应分离。尚未实现的能力标为 NOT_VERIFIED。

## 离线元数据兼容检查

```bash
python3 scripts/verify_lab_metadata.py evidence/<RUN_ID>
python3 -m unittest discover -s tests -p 'test_lab_metadata.py' -v
```

现有 DNS、Service 的三阶段与 Calico NetworkPolicy 的五阶段分别校验，不强制把历史策略阶段压成三阶段。校验运行目录、场景、阶段、probe_exit_code 与 probe_status 一致；缺失、无效或未支持的元数据返回 NOT_VERIFIED 和非零退出。

METADATA_PASS 只代表必要元数据结构一致，不代表哈希、事件顺序、真实请求、根因或恢复证据已独立验证；仍需执行对应场景的验收步骤。该工具不连接 Kubernetes、不执行故障注入、不修改证据，也不覆盖专用 PMTU/VM 校验器。

## 离线阶段完整性检查

```bash
python3 scripts/verify_lab_integrity.py evidence/<RUN_ID>/baseline
python3 -m unittest discover -s tests -p 'test_lab_integrity.py' -v
```

对每个所需阶段分别运行。检查现有 GNU SHA256SUMS 格式、必需文件、清单唯一性、完整文件集合和文件内容摘要；拒绝缺失、额外、重复、损坏或非普通文件。仅接受现有采集器生成的平面阶段目录；不替换 PMTU/VM 专用校验器。校验期间应保持目录静止，不对并发修改的目录作保证。

INTEGRITY_PASS 仅说明阶段文件与当前清单一致，不验证清单来源、未被清单覆盖的根目录 environment.json、时间顺序、元数据语义或真实数据面。仍需独立元数据与场景验收；重算清单不能证明真实实验发生。

## 统一离线证据报告（v1）

```bash
python3 scripts/report_lab_evidence.py "evidence/$RUN_ID"
python3 scripts/report_lab_evidence.py "evidence/$RUN_ID" --format markdown > /tmp/lab-report.md
```

默认输出 JSON（schema_version: 1），也可输出 Markdown。仅对 DNS、Service 三阶段与 NetworkPolicy 五阶段的必需目录执行现有完整性检查；全部通过后才读取并校验阶段元数据。每个阶段的完整性状态单独列出，任何必要检查失败均返回 NOT_VERIFIED 和退出码 1；成功返回 OFFLINE_CHECKS_PASS 和退出码 0。

报告不会修改证据、不连接集群、不输出原始日志或环境对象。仅支持静止目录，非必需阶段及根目录其他文件不属于该报告的验证范围。即便离线检查通过，data_plane 始终为 NOT_VERIFIED；根因、恢复、时间顺序、清单真实性及根环境文件完整性需另行验证。该输出可作为 RCA 报告的检查附件，不是 RCA 结论。

## Hubble 真实观测证据接入验收要求（待实现）

已交付离线 JSONL 结构摘要、CLI、固定版本格式回归和合成教学样本，参见 [LAB-07](../scenarios/cilium-policy/README.md)。这些成果仅验证离线格式与课堂练习，不是实时流采集或数据面验收。

独立 Cilium 环境需记录 Kubernetes、内核、Cilium、Hubble CLI/Relay 版本与实际 Service proxy 模式。使用实验范围内的合成请求和限定观测窗口，不采集生产流量。

每次实验至少保存：

- 请求结果、时间窗、源和目的身份或实验标签、端口及阶段。
- 原始结构化流输出、命令退出状态、可用性/事件丢失状态；解析失败与空结果分开。
- 预期的允许/拒绝对照，以及恢复后的相同请求断言。必要时用独立数据面观察交叉验证。
- L7 证据仅在对应 L7 可见性已配置并验收时使用。未观察到 DROPPED 不能推出不存在丢包。
- 只公开经审查的合成实验数据；不公开凭证、真实地址或生产日志。

沿用现有 phase-status.json、command-status.tsv、SHA256SUMS。SHA256 证明文件完整性而非根因真实性；不同观测点、阶段或请求的记录不能仅凭时间相近就视为同一请求。

## P0 交付顺序

1. 文档与场景状态一致（本次变更）。
2. 固化现有证据契约与生命周期兼容测试。
3. 独立 Cilium Provider、Local Observer、Relay 聚合健康已通过历史验收，离线摘要器与教学测试已交付；真实 Hubble 采集和请求关联仍待实现。
4. 一次性 Cilium Kind 不同 Worker 正常业务 PodIP、ClusterIP、Service DNS、快照审计及 SHA256 已通过历史 CI；统一离线报告器已合并。策略对照、流证据关联与恢复仍待实现。参见 [策略验收设计](../scenarios/cilium-policy/policy-acceptance.md)。
5. 按原编号完成 Envoy 与 Istio 的自动化闭环。

Kind 快速路径保持不变；Containerlab、独立 VM 与课程构建属于后续独立交付。数学及 AI 课程从 [课程导航](../courses/README.md) 进入，不依赖网络实验集群。

参考：[7 天学习路径](learning-path/README.md) · [Kind 集成验收](kind-integration.md) · [RCA 报告模板](../evidence/report-template.md)。
