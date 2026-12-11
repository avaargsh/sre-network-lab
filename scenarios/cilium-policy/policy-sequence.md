# LAB-07 三阶段策略对照教学契约（v1）

本练习只使用人工构造的记录，不连接 Kubernetes、不改变策略、不发送网络请求。输入必须声明 `kind: synthetic-policy-sequence` 和整数 `schema_version: 1`，包含按 baseline、fault、recovery 排列的三条记录。

| 阶段 | 教学策略状态 | 主请求结果 | 独立对照结果 |
| --- | --- | --- | --- |
| baseline | OPEN | RESPONSE_OK | RESPONSE_OK |
| fault | RESTRICTED | NO_RESPONSE | RESPONSE_OK |
| recovery | OPEN | RESPONSE_OK | RESPONSE_OK |

所有阶段的 `request` 使用同一固定合成请求身份（fixture-client、fixture-echo、GET /、整数 5678），避免改变请求对象后误判恢复。拒绝缺失/乱序阶段、主请求 DNS_ERROR/HTTP_ERROR/UNKNOWN、对照失败、恢复状态不符及错误请求身份。

`lab07_policy_sequence.assess(record)` 的 SYNTHETIC_SEQUENCE_CONSISTENT 只证明教学记录与预期一致；NO_RESPONSE 不证明拒绝由策略引起，OPEN/RESTRICTED 是教学标签而非实际策略快照，对照正常也不排除其他竞争假设。实际策略、转发路径、流记录关联、恢复和根因均未验证。

专项测试：

```bash
python3 -m unittest discover -s tests -p 'test_lab07_policy_sequence.py' -v
```

历史跨节点正常业务基线已在 PR #74 通过真实 CI（https://github.com/avaargsh/sre-network-lab/actions/runs/48283954777）；统一离线报告器已在 PR #75 合并。本模块独立于真实业务基线，不替代真实策略验收。下一阶段应独立评审真实实验的身份、策略快照、对照、恢复、清理及观测证据要求。
