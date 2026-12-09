# LAB-07 离线基线验收报告

在解压后的可信实验归档副本上运行：

```bash
python3 scripts/report_lab07_baseline.py application-baseline
python3 scripts/report_lab07_baseline.py application-baseline --require-distinct-nodes
```

报告输出 JSON v1，先检查原始 SHA256 清单覆盖范围和文件内容，再执行独立快照审计。完整性失败时不继续解析快照；快照失败保留已通过的完整性状态。默认兼容历史同节点归档；严格模式要求不同节点快照。两项校验和所选节点要求全部满足时返回 OFFLINE_CHECKS_PASS 与退出码 0，否则返回 NOT_VERIFIED 与退出码 1。不读取预先生成的审计摘要作为通过依据，也不输出原始 Pod 标识、地址或响应正文。

报告中的 authenticity、data_plane、policy、flows、recovery 始终为 NOT_VERIFIED。不同节点快照不等于底层路径证明，哈希不等于来源认证。本工具只支持静止、已审查的正式 baseline 目录，不修改归档或访问集群。

本地六项组合逻辑单测（模拟校验器返回值）通过；另外使用实际未修改的 #73 归档 16273353053 和精确依赖代码执行 CLI：22 个文件完整性通过、快照一致，默认模式 exit 0，严格不同节点模式 exit 1。新候选远端 CI 待验收。
