# Cilium 独立 Kind Provider（Day 4）

本阶段只验证 Provider 安装与组件健康，不是 NetworkPolicy、Hubble Flow 或 Service 数据面的 E2E。

| 组件 | 候选基线 |
| --- | --- |
| Kind | v0.33.0 |
| Kubernetes | v1.36.4，节点镜像 digest 固定 |
| Cilium Helm chart | 1.20.5 |
| 集群 | sre-cilium-lab，1 Control Plane + 2 Workers |
| CNI | disableDefaultCNI: true；仅 Cilium |
| IPAM | Kubernetes PodCIDR |
| Service proxy | 保留 kube-proxy（iptables），replacement=false |
| Hubble | agent + Relay；UI 不启用，不暴露外部入口 |

仅在专用可回收 Linux 实验机器或 GitHub-hosted runner 使用。Kind 节点共享宿主机内核；不得在生产节点、已有 Cilium 宿主机或不满足内核要求的主机上执行。先检查 Docker、内核与 cgroup 环境、资源和网段冲突。不要叠加 Calico/kindnet，不要改宿主机 BPF/cgroup 配置来强行通过。

[拓扑](cilium.yaml) · [Helm values](cilium-values.yaml) · [Provider smoke workflow](../../.github/workflows/cilium-kind-smoke.yml)

CI 使用一次性集群并明确限定 kubectl/Helm context；节点启动时未安装 CNI 导致 NotReady 是预期现象，不能在安装 Cilium 前等待节点 Ready。安装后检查三节点与 Cilium DaemonSet、Operator、CoreDNS、kube-proxy、Hubble Relay 就绪，以及实际 ConfigMap 模式与 Relay EndpointSlice。仅收集合成环境中的版本、配置和组件状态，不采集外部网络流量或凭证。最终清理该临时集群。

成功输出 PROVIDER_READY_ONLY；不代表已验证真实应用连通性、Hubble 流或策略。失败不得继续执行后续实验。CI 结果必须按具体提交与运行记录确认。


### 本地 Observer 健康门禁（历史验收通过）

在原有组件就绪检查后，CI 在一次性实验集群的一个 Cilium agent 容器内，通过本地 Unix socket 调用 `hubble status`，使用显式 context 和连接/请求/外层超时；检查退出状态及 JSON 版本字段，并将 `hubble-local-status.json` 随既有 Provider 状态归档。参考固定版本 [status 实现](https://github.com/cilium/cilium/blob/v1.20.5/hubble/cmd/status/status.go)（gRPC health 与 ServerStatus）及 [Observer 协议](https://github.com/cilium/cilium/blob/v1.20.5/api/v1/observer/observer.proto)。该检查不导出流记录、不访问生产环境、不改变策略。成功标记为 `HUBBLE_LOCAL_HEALTH_ONLY`，只代表选定 agent 的本地 Observer 健康；不证明全部 agent、Relay 连通、实际流采集、策略判定或业务恢复。新增检查须经对应 CI 验收，不能引用历史 Provider CI 代替。


### Relay 聚合健康门禁（历史验收通过）

在既有本地 Observer 门禁后，核对一次性集群中三个位于不同节点的 Ready Agent，并确认 Relay Service 使用内部 ClusterIP、TCP 80。由现有 Cilium 容器内的 Hubble CLI 查询 Relay ServerStatus，不新增对外入口。首次候选 CI 的 Agent 宿主网络 DNS 解析失败（run 48230984457），因此改用 Kubernetes API 返回的内部 IPv4 ClusterIP，保存 Service JSON；该检查不验证集群 DNS，不能代替普通 Pod 内 DNS 验收。有限次重试，检查显式 connected=3、unavailable=0 和非空 version；保存最后一次状态及 Agent 清单。参考 [v1.20.5 Relay 聚合实现](https://github.com/cilium/cilium/blob/v1.20.5/pkg/hubble/relay/observer/server.go) 与 [打印器格式测试](https://github.com/cilium/cilium/blob/v1.20.5/hubble/pkg/printer/printer_test.go)。计数一致只证明聚合健康，不证明三条连接的逐一身份绑定、流覆盖或请求结果；不采集流记录，不改变策略。精确候选 `f08fcd1` 的 [Provider CI](https://github.com/avaargsh/sre-network-lab/actions/runs/48239018192) 已通过本地 Observer、Relay 聚合计数、证据归档及清理；合并提交 `1cec1f0`。此为历史验收，后续变更仍需重新验证。

## 后续验收

1. 单独建设实验命名空间中的合成请求、允许/拒绝及恢复矩阵。
2. 在限定观测窗口内关联源/目的及实际请求结果，保存 Hubble 原始结构化流与观测状态；不能仅凭没有 DROPPED 判定成功。
3. 单独创建 kube-proxy replacement profile，核对 cgroup v2、节点隔离、API server 直连和实际 Service 行为；不得把本阶段结果移用到 replacement。

参考：[Cilium Kind 安装](https://docs.cilium.io/en/stable/installation/kind/) · [Hubble](https://docs.cilium.io/en/stable/observability/hubble/setup/) · [Kind release images](https://github.com/kubernetes-sigs/kind/releases) · [Kubernetes compatibility](https://docs.cilium.io/en/stable/network/kubernetes/compatibility/).
