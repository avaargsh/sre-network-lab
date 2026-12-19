# Agent Engineering Studio · LangGraph 企业级 Agent 开发实战

接续 [LLM Studio](../llm-studio/README.md) 与 [AI Infra Studio](../ai-infra/README.md)，面向 SRE、AI Infra 工程师及大模型学习者。建议 12 讲 × 3 小时（36 小时），原理 30%、实操 50%、故障与验收 20%。本模块真实实验独立运行。统一网页构建提供 12 讲独立进阶阅读、交互预测、合成观测回放与下载入口，不计入原 88 讲或 Slidev 课件统计。

## 课程导航

| 课次 | 教案 | 参考实验 | 首轮边界 |
|---|---|---|---|
| 01 | [LangGraph 基础与 Codex](lessons/01-langgraph-codex.md) | graph_basics | 真实图运行 |
| 02 | [WeKnora 部署/API与排障](lessons/02-weknora.md) | clients | 真实本机 HTTP/SSE，真实服务待验 |
| 03 | [模型接入与搜索总结](lessons/03-model.md) | clients, rag | 真实 HTTP 协议模拟服务，结构化生成 |
| 04 | [经典 RAG](lessons/04-classic-rag.md) | rag | 真实图、合成检索和总结 |
| 05 | [多知识库智能路由](lessons/05-routing.md) | rag | 规则分类、ACL、覆盖性检查 |
| 06 | [ReAct 与工具/Skills](lessons/06-react.md) | react | 真实 ToolNode、HTTP 工具调用适配 |
| 07 | [短期/长期记忆](lessons/07-memory.md) | persistence | 真实 SQLite、独立 PostgreSQL CI |
| 08 | [Agentic RAG](lessons/08-agentic-rag.md) | rag | 有界质量检查与 24 题固定回归 |
| 09 | [人工审批](lessons/09-hitl.md) | persistence | 真实 interrupt、恢复、合成工单 |
| 10 | [多 Agent 协作](lessons/10-multi-agent.md) | capstones | 真实图、脚本角色 |
| 11 | [智慧政务客服](lessons/11-government.md) | project_domain / project_api | 多轮政务 API、50 条合成政策回归 |
| 12 | [职位推荐助手](lessons/12-job-assistant.md) | project_domain / project_api | 多轮职位 API、30 条合成岗位回归 |

## 学生与教师入口

- [学习指南、评分标准和阶段验收](LEARNING-GUIDE.md)：预测 → 运行 → 故障 → 独立实现 → 口述。
- [12 讲可执行 Notebook](notebooks/)；每课两组实际代码实验，包含断言与故障变式。
- [独立编程练习入口](practice/student.py)：48 个分层公开检查，按课反馈；参考实现单独保存在 `practice/reference.py`。
- `python -m practice.check --lesson 01` 检查学生实现；`--reference` 仅验证参考答案。
- [生产排障思维专项：12 个独立故障/恢复回放](INCIDENT-LABS.md) · [学生工作单](INCIDENT-WORKSHEET.md) · [教师参考](INCIDENT-INSTRUCTOR.md)。

## 浏览器学习入口

完整仓库中运行 `python courses/math-for-programmers/courseware/build.py --output /tmp/sre-courseware`，再运行 `python -m http.server 8765 --bind 127.0.0.1 --directory /tmp/sre-courseware`，打开 `http://127.0.0.1:8765/course-agent-engineering.html`。亦可从统一 `learning-path.html` 进入。12 讲共有 24 个分步情境，先读已知条件，预测终态，再逐步揭示教学路径和本地实验导出的 JSON 观测值。观测快照由 `python scripts/export_incident_replays.py --check` 对照实际 Python 回放校验（在本课程根目录执行）。

网页不运行 Python/真实模型，也不直接连 WeKnora；真实 Node、SQLite 和 HTTP 实验下载完整源码包后按本地指南执行。自我完成标记独立保存在当前浏览器 origin，不同步、不评分、不作为正式能力认证。公开预览不等于 Cloudflare 已部署。

## 课程架构

```mermaid
flowchart TD
    User[用户请求] --> G[LangGraph StateGraph]
    G --> R[分类与权限路由]
    R --> K[WeKnora 检索]
    R --> T[只读工具]
    K --> M[OpenAI 兼容模型]
    T --> M
    M --> V[引用及结果检查]
    V --> H{需要人工审批?}
    H -->|否| O[回答]
    H -->|是| A[暂停和恢复]
    A --> O
    G <--> P[(SQLite Checkpoint / 长期记忆)]
```

## 快速开始（本地 CPU，无模型 Key）

```bash
cd courses/agent-engineering
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
python -m unittest discover -s tests -v
python -m labs.evaluate
python -m labs.evaluate_projects
python -m labs.graph_basics serial
python -m labs.graph_basics parallel
python -m labs.graph_basics conditional
python -m labs.graph_basics loop
python -m labs.rag "年假和报销"
python -m labs.rag "年假" --agentic
python -m labs.react
python -m labs.persistence memory --thread demo --message "我的方向是 SRE"
python -m labs.persistence memory --thread demo --message "继续学习"
python -m labs.persistence approval --thread ticket-demo
python -m labs.persistence approval --thread ticket-demo --resume approved
python -m labs.capstones
```

每次审批演练使用新的 thread ID。演示只产生本地 SQLite 文件，不调用真实工单。严禁将服务端授权替换为由用户自行提供的 thread ID 或知识库列表。

依赖锁文件记录此首轮 Python 3.12/Linux 实验安装的全部依赖版本；不包含 wheel 哈希，其他平台可能需适配。默认实验不连接外部服务，不需要 GPU 或 K8s；HTTP 协议实验只使用本机合成服务。

### 进阶真实服务验收

- [P1 WeKnora / OpenAI 兼容接口联调](LIVE-LAB.md)：实际部署、参数对比、SSE、结构化输出、Function Calling、脱敏门禁。
- [P4 综合项目：真实 FastAPI 多轮 API 与 SSE](PROJECTS-LAB.md)：合成政策、岗位评分、持久化与明确偏好授权。
- [P2 PostgreSQL 16 恢复实验](POSTGRES-LAB.md)：独立依赖与 CI job，真实数据库子进程恢复、Store 命名空间及审批。
- 24 条合成 RAG 数据集对比 classic/agentic 共 48 次回归，测试流程与引用 ID；不代表模型语义正确性或性能。

## 教学规范

每讲采用 25 分钟原理、20 分钟架构、25 分钟演示、50 分钟实操、30 分钟故障演练、15 分钟验证、15 分钟口述。先预测，再运行，再通过证据解释差异；不可将模型文字、合成结果或成功 HTTP 响应直接当作事实或生产证据。

[实验记录模板](EVIDENCE.md) · [本轮验证记录](VERIFICATION.md) · [后续实施计划](ROADMAP.md)

官方资料：[Graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api)、[Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)、[Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)、[WeKnora 官方项目](https://github.com/Tencent/WeKnora)、[Codex 开发工作流](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)。
