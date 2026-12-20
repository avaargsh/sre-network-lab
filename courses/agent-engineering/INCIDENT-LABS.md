# 生产排障思维训练｜12 个可复现情境

本专项对应原有 12 讲，每次 30 分钟，放入各讲既有故障演练时间，不额外增加 36 小时课时。面向 SRE/Agent 工程师；目标是通过可观察证据解释状态和故障，而不是背错误码。所有场景使用合成数据，不访问真实模型、WeKnora 或真实业务环境。第 02 课是真实本机 HTTP 连接到模拟服务，其余模型/检索/研究回调均按场景标记模拟或真实框架边界。

## 如何开始

在课程根目录已激活 Python 3.12 环境并安装 `requirements.lock.txt`：

```bash
# 先只看故障证据，不看恢复代码或教师答案
python -m labs.incidents --lesson 01
# 写完假设、证据、修复计划后，对照隔离恢复情境
python -m labs.incidents --lesson 01 --stage recovery
# 检查全部回放是否符合独立断言
python -m unittest discover -s tests -p test_incidents.py -v
```

替换课次 01–12。每次启动一个独立场景，命令输出 JSON 观测结果而不是自动判断学生诊断是否正确。退出码 0 只表示命令完成；`denied`、`rejected`、`clarify`、`conflict`、`no_evidence` 可能是正确保护行为。恢复情境是教学对照，不是对原始状态进行就地修改。SQLite 场景在临时目录内运行，退出后清理；第 09 课前后是两个独立、明确选择的合成审批情境，不是把一次真实拒绝改成批准。

## 标准排障方法（每课 30 分钟）

1. **预测（3 分）**：从告警现象推导至少两条竞争假设。例如空检索可能是没有证据，也可能是接口故障。
2. **取证（7 分）**：执行故障情境并记录实际 JSON 字段、节点更新、调用次数或状态版本；按证据排除假设，禁止先扩大权限、增加重试或重启全部服务。
3. **最小改动（8 分）**：选择一个变量提出修复计划，检查是否越过安全边界；再观察恢复情境。
4. **回归（7 分）**：执行独立检查，另造一个负例（教师建议见下）。说明对照是否证明了因果关系，哪些生产因素未测。
5. **复述（5 分）**：不用工具名堆砌，用“为什么发生 → 如何知道 → 如何恢复 → 如何防再发”完成口述，填写 [工作单](INCIDENT-WORKSHEET.md)。

## 故障任务索引

| 课次 | 值班现场现象 | 先回答、再观察的竞争假设 | 取证字段（不预填结果） | 学生变式任务 |
|---|---|---|---|---|
| 01 | 图编排在并行阶段停止，finish 未执行 | 节点本身失败？并行状态通道写冲突？ | exception、value、finished | 让左右分支更新不同字段，比较是否仍需 reducer |
| 02 | 知识搜索返回拒绝，业务方说“知识库没数据” | 服务不可达？凭据/授权失败？有效空检索？ | http_status、error、evidence_count | 另造 HTTP 200 空 data；验证与拒绝的区别 |
| 03 | 模型输出可解析但被校验层拒绝 | JSON 格式错误？引用不在本次证据中？ | supplied_ids、returned_ids、status | 注入空引用数组，验证不会误放行 |
| 04 | 用户问题无回答，模型监控无调用 | 模型服务挂了？检索为空且提前兜底？ | search_calls、model_calls、evidence_count、status | 注入检索 ServiceError，比较 unavailable 与 no_evidence |
| 05 | 多业务问答被拒绝，检索服务正常 | 分类无结果？请求范围超出授权？ | authorized、searched_kbs、status | 只允许 finance 查询 HR 内容；证明搜索次数仍为零 |
| 06 | 模型发出工具请求，但无工具结果 | 执行器异常？模型选中了未注册工具？ | attempted_tool、tool_messages、final、status | 同一 tool_call_id 重复出现，验证适配器拒绝 |
| 07 | 进程恢复后聊天历史看似丢失 | checkpoint 未持久化？会话 key 改变？ | history、original_history、same_thread | 保持相同 thread 再恢复，另外创建隔离 thread |
| 08 | Agentic RAG 多次检索后不再回答 | 框架死循环？质量门拒绝且预算耗尽？ | attempts、quality_checks、distinct_queries、status | 第一次质量门通过时应只检索一次 |
| 09 | 工单等待后无记录 | 暂停未恢复？明确拒绝？执行数据库故障？ | paused、decision、before_tickets、after_tickets、status | 对同一 operation_id 重复走合成批准，验幂等 |
| 10 | 多角色研究流程完成但没有报告正文 | Writer 崩溃？评价器没有通过？ | attempts、evidence_count、report | 研究首次就返回非空证据，确认少一次重试 |
| 11 | 政务客服重复要求信息 | 模型忘记上下文？办理地区仍未确认？ | first_missing、status、citation_ids、expired_status、turn | 使用另一合成辖区，验证不混用政策；测试失效日期 |
| 12 | 职位助手提交偏好发生冲突 | 用户数据格式错误？客户端持有旧 revision？ | turn_before、turn_after、min_salary、matched_ids、excluded_sre_b | 重试前再出现一次新写入，旧 revision 应继续拒绝 |

教师可以让学生只看此任务表与故障 JSON，独立解释，不提前展示恢复结果。源代码位于 [labs/incidents.py](labs/incidents.py)，公开验收位于 [tests/test_incidents.py](tests/test_incidents.py)。不把公开测试作为隐藏考试。学生修改应限定在独立练习分支或临时副本，不改课程原始测试期望来“通过”。

## 生产迁移时的排查顺序

先检查客户端输入、身份、会话及配置版本，再查网络和 HTTP（连接、超时、状态码），然后查检索服务（授权、文档解析、索引状态、召回和重排），再查图节点（条件分支、状态增量、预算、异常）、模型（输出协议、引用或工具调用）、状态存储（会话键、checkpoint、revision）和副作用（审批、幂等）。一次仅改变一个维度，记录变更前后同口径的证据。服务实际部署、认证授权、多进程一致性、负载与灾备需另行验收。

完成工作单后，教师使用 [教师参考](INCIDENT-INSTRUCTOR.md) 逐项核对。
