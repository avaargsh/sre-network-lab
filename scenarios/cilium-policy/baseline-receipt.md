# LAB-07 正常业务基线回执契约（v1）

本契约仅定义合成业务正常访问的离线一致性检查，已接入专用一次性 Kind 实验采集器。离线函数本身不是实际 Kubernetes、DNS、Service 或策略 E2E 验收，也不证明回执来源。

`lab07_baseline.assess(record)` 接受 JSON 对象：`schema_version: 1`、`scenario: cilium-policy`、`phase: baseline`、`probes`。三个 probe 分别使用 `path: pod-ip / cluster-ip / service-dns`，每条需要整数 `exit_code: 0`、整数 `http_status: 200`、完全相等的 `body: sre-lab07-ok`。三个 path 各出现一次；缺失、重复、非预期路径、类型错误或请求结果不符合契约，均为 `NOT_VERIFIED`。调用方负责从合成服务真实采集结果，不能用预置值替代采集。

成功仅返回 `BASELINE_RECEIPTS_CONSISTENT`；不验证目标地址、客户端与后端身份、请求时序、证据哈希、真实性或 Hubble 关联。采集器已保存目标地址、Pod/Service/EndpointSlice 快照和请求起止时间；独立身份及时间顺序的静态审计已合并，独立哈希校验器已合并，真实 CI 封存接入为候选，实时关联仍未实现。

离线函数不连接集群、不修改资源、不执行网络请求。专项回归：

```bash
python3 -m unittest discover -s tests -p 'test_lab07_baseline.py' -v
```

## 一次性 Kind CI 接入（历史正常业务验收通过）

Cilium Kind provider smoke 在现有 Relay 检查后创建专用 `sre-lab07-baseline` 命名空间和两个合成业务 Pod，以及内部 ClusterIP Service。仅在该工作流创建的一次性集群运行；不复用既有命名空间，不执行故障注入或真实流采集。保留实际 Pod/Service/EndpointSlice 快照、三条请求目标、开始结束时间、原始 stdout/stderr 与命令退出码。`scripts/lab07_receipts.py` 从保存的 stdout 尾部解析 HTTP 状态，最多去掉一个 http-echo 正文末尾换行，再调用既有回执契约；缺失或异常返回 NOT_VERIFIED 和非零退出。产物随原工作流状态归档，集群仍由原清理步骤处理。精确候选 `0566bac` 的 [真实 CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48247563735) 日志记录三个请求均 HTTP 200、exit 0、正文 sre-lab07-ok，输出 BASELINE_RECEIPTS_CONSISTENT 与 APPLICATION_BASELINE_ONLY；归档和清理均成功。合并提交 `b0395ad`。本记录不证明跨节点、策略、Hubble 关联或恢复。

## 离线证据关联审计目标

- 对照固定实验命名空间、客户端和后端 Pod 名称、UID、Ready 状态及节点，拒绝缺失或重复身份；记录是否同节点，不把未记录的跨节点路径视为通过。
- 从已保存的 Service 和 EndpointSlice 快照核对内部 VIP、TCP 端口、后端 UID、地址及就绪条件；对照三条 target 记录与固定实验路径。
- 核对 UTC 请求开始/结束时间、顺序、原始退出码与响应回执；缺失、矛盾或解析错误返回 NOT_VERIFIED。单次快照不能证明请求时刻身份未变，秒级时间戳不能推导精确时延。
- 设计独立静态证据清单与校验，不以重算哈希证明真实性。审计不执行网络请求或修改集群，不输出生产信息；策略、流关联、恢复必须另行验收。

## 离线快照审计（已合并）

```bash
python3 scripts/lab07_audit.py <extracted-artifact>/application-baseline
python3 -m unittest discover -s tests -p 'test_lab07_audit.py' -v
```

仅针对静止、可信来源的实验目录，读取固定名称的文件，核对两个 Pod 的名称、标签、命名空间、UID、节点和 Ready 状态；Service 与 EndpointSlice 单一 IPv4 后端、端口、地址、UID 和节点一致；三个固定请求目标及 UTC 起止顺序一致；从原始响应和退出码重新计算回执并与保存的 JSON 比较。`SNAPSHOT_AUDIT_PASS` 只表示这些记录内部一致，节点分类 `SAME_NODE_SNAPSHOT` / `DISTINCT_NODE_SNAPSHOT` 不是实时转发路径证明。失败返回 NOT_VERIFIED 和非零退出。未验证文件清单、来源真实性、请求期间身份变化、精确时延、Hubble 关联、策略或恢复。此工具不执行请求或修改集群。

本地专项测试 12/12 通过，并针对 GitHub Actions 48247563735 的原始 ZIP 归档（artifact 16258225529）独立复验通过，结果为 SAME_NODE_SNAPSHOT。真实归档仅在本地读取，未提交原始数据到仓库。精确候选 `9f15bce` 的[离线契约 CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48249215216) 共运行 310 项，303 通过、7 跳过；12 项审计测试全部通过。普通 Kind DNS/Service CI 亦通过，已合并 `cada83b`。

## 真实 CI 审计门禁（历史验收通过）

在现有一次性 Cilium Kind 工作流生成业务回执后，新增独立离线快照审计步骤。审计退出非零即令工作流失败；输出写入 `application-baseline-audit.txt`，与现有原始证据一起归档，原有 always 归档与清理步骤不变。审计脚本及相关测试变更触发该工作流。精确候选 `eb40394` 的 [真实 Cilium CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48250883233) 已通过正式三路径、独立审计（SAME_NODE_SNAPSHOT）、归档及清理；合并提交 `2480b6b`。仍不证明跨节点转发、真实性、哈希完整性、策略、流关联或恢复。

### Service 启动就绪与正式基线分离（已合并）

首次审计门禁候选 `5e9741e` 的 [真实 CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48250031361) 在正式业务基线失败：PodIP、Service DNS 返回 200，但 ClusterIP 连接失败（curl 7/HTTP 000）；审计步骤未运行，归档与清理成功。原始归档 16257603930 中 EndpointSlice 已 Ready，两个 Pod 位于同一 Worker，三次请求发生在同一秒。现象与 Service 数据面启动收敛延迟相容，但不能确认根因。

在正式三路径检查之前增加独立的有界启动检查，最多 8 次、间隔 2 秒；仅允许明确的连接失败回执（rc=7 且 HTTP 000 空正文）重试，其他异常直接失败。实际成功需退出码 0、HTTP 200 与精确正文。各次尝试的原始记录保存于 application-startup/<attempt>，不覆盖正式 application-baseline 证据；正式基线依旧只执行原有三条检查，不增加重试或降低断言。该变更不是性能或首请求可靠性验收，也不证明根因。精确候选 `eb40394` 的真实 CI 通过，历史失败根因仍未证明。

## 正式基线 SHA256 封存门禁（历史验收通过）

独立校验器已通过 [PR #71](https://github.com/avaargsh/sre-network-lab/pull/71) 合并（`2734120`），其离线契约及默认 Kind DNS/Service CI 均成功。新门禁在正常业务基线和快照审计均成功后、归档前生成 `application-baseline/SHA256SUMS`，随后调用校验器；拒绝已存在清单或非真实目录，临时清单在目录外生成，校验失败使工作流失败，仍保留原 always 归档与清理步骤。

```bash
python3 scripts/verify_lab07_integrity.py <extracted-artifact>/application-baseline
```

范围为正式基线目录的 22 个必需文件及同目录其他已列入清单的普通文件，不含清单自身、独立启动尝试、审计文本和其他 Provider 状态。摘要输出 `application-baseline-integrity.txt` 与原始证据一起归档。只证明静止文件与清单一致，不证明真实性、采集前完整性或策略/流/实时转发；不对并发写入目录提供保证。历史归档的本地新封存不是原始采集清单验收。精确候选 `4334a43` 的 [真实 CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48283123117) 通过正式业务、快照审计、22 文件 SHA256 校验、归档和清理，合并提交 `3b54f31`。原始 artifact 16273353053 的采集时清单已在本地独立比对，22/22 一致；不证明来源真实性。

## 跨 Worker 正常业务基线（候选）

保留专用一次性三节点 Kind 集群及原有 kube-proxy 模式。工作负载使用固定实验节点 hostname selector：后端在 `sre-cilium-lab-worker`，客户端在 `sre-cilium-lab-worker2`。正式请求前从已保存的 Pod 快照检查实际节点归属，不接受调度到同一节点；现有启动就绪检查、三路径 HTTP 回执、EndpointSlice 核对及 SHA256 封存不变。审计命令增加 `--require-distinct-nodes`，同节点证据返回非零退出，默认模式仍兼容历史同节点归档。新增两个 CLI 回归测试。此候选只验证不同节点部署下的正常业务，尚需真实 CI 通过，不证明具体底层路径、策略、Hubble 流关联或恢复。
