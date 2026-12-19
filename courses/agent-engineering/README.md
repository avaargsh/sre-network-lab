# Agent Engineering Studio · LangGraph 企业级 Agent 开发实战

接续 [LLM Studio](../llm-studio/README.md) 与 [AI Infra Studio](../ai-infra/README.md)，面向 SRE、AI Infra 工程师及大模型学习者。建议 12 讲 × 3 小时（36 小时），原理 30%、实操 50%、故障与验收 20%。本模块独立运行；暂不并入现有 88 讲统一浏览器/Slidev 站点。

## 课程导航

| 课次 | 教案 | 参考实验 | 首轮边界 |
|---|---|---|---|
| 01 | [LangGraph 基础与 Codex](lessons/01-langgraph-codex.md) | graph_basics | 真实图运行 |
| 02 | [WeKnora 部署/API与排障](lessons/02-weknora.md) | clients | HTTP 契约模拟，现场部署待验 |
| 03 | [模型接入与搜索总结](lessons/03-model.md) | clients, rag | 模型契约模拟 |
| 04 | [经典 RAG](lessons/04-classic-rag.md) | rag | 真实图、合成检索和总结 |
| 05 | [多知识库智能路由](lessons/05-routing.md) | rag | 规则分类与 ACL 实验 |
| 06 | [ReAct 与工具/Skills](lessons/06-react.md) | react | 真实 ToolNode、脚本模型 |
| 07 | [短期/长期记忆](lessons/07-memory.md) | persistence | 真实 SQLite，PostgreSQL 待实测 |
| 08 | [Agentic RAG](lessons/08-agentic-rag.md) | rag | 有界重试原型 |
| 09 | [人工审批](lessons/09-hitl.md) | persistence | 真实 interrupt、恢复、合成工单 |
| 10 | [多 Agent 协作](lessons/10-multi-agent.md) | capstones | 真实图、脚本角色 |
| 11 | [智慧政务客服](lessons/11-government.md) | capstones | 虚构地区与政策数据 |
| 12 | [职位推荐助手](lessons/12-job-assistant.md) | capstones | 合成岗位、确定性评分 |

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

依赖锁文件记录此首轮 Python 3.12/Linux 实验安装的全部依赖版本；不包含 wheel 哈希，其他平台可能需适配。真实 WeKnora + 模型调用仅在授权隔离环境按第 02、03 讲手动配置，默认不出网，不需要 GPU 或 K8s。

## 教学规范

每讲采用 25 分钟原理、20 分钟架构、25 分钟演示、50 分钟实操、30 分钟故障演练、15 分钟验证、15 分钟口述。先预测，再运行，再通过证据解释差异；不可将模型文字、合成结果或成功 HTTP 响应直接当作事实或生产证据。

[实验记录模板](EVIDENCE.md) · [后续实施计划](ROADMAP.md)

官方资料：[Graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api)、[Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)、[Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)、[WeKnora 官方项目](https://github.com/Tencent/WeKnora)、[Codex 开发工作流](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)。
