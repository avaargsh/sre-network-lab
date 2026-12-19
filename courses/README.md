# SRE Network Lab · 教学体系

本仓库采用「先建立直觉 → 数学/原理 → Notebook 实验 → 复述 → 验收」路径。Slidev 只展示课堂重点，Notebook 保留代码、数值断言与练习。默认使用 CPU 和合成数据。

## 学习路线

| 顺序 | 模块 | 课程内容 | 入口 |
| --- | --- | --- | --- |
| 1 | Math Studio | 18 讲：数学通识、数值、概率、优化与控制 | [课程](math-for-programmers/README.md) |
| 2 | AI Foundations | 11 讲：搜索、逻辑、概率、经典机器学习与强化学习 | [课程](ai-foundations/README.md) |
| 3 | Deep Learning Studio | 16 讲：神经元、训练、CNN/RNN、Attention、Transformer 与小型 LM | [课程](deep-learning/README.md) |
| 4 | LLM Studio | 13 讲：Tokenizer、GPT、预训练、KV Cache 与推理评估 | [课程](llm-studio/README.md) |
| 5 | Post-Training Studio | 12 讲：SFT、LoRA/QLoRA、DPO、PPO/GRPO 与独立评估 | [课程](post-training/README.md) |
| 6 | AI Infra Studio | 18 讲：GPU、并行训练、通信、推理与资源治理 | [课程](ai-infra/README.md) |
| 并行实践 | SRE 网络实验 | 7 天环境与证据化排查；仅授权隔离环境 | [学习手册](../docs/learning-path/README.md) |

六个模块当前共 88 讲。AI Infra 的 GPU、推理引擎与 Kubernetes 章节包含离线教学模型，真实设备与集群验收独立。已有网络实验保持独立，不要求为数学及模型实验操作集群。

## 独立进阶模块

[Agent Engineering Studio（12 讲）](agent-engineering/README.md)：LangGraph + Codex + WeKnora + RAG + Multi-Agent，36 小时实战。统一站点生成独立进阶入口 `course-agent-engineering.html`（12 讲、分步预测、合成证据回放、本地进度与完整源码下载）；真实 LangGraph/SQLite/HTTP 实验仍使用本地独立 Python 环境，不改变上面的六门课程与 88 讲主课程统计。浏览器回放不是 Python 执行，也不承诺 Slidev 课件或部署上线。

## 授课原则

- 一课一个重点：问题、图解、公式、最小代码、预测、实测、口述。
- 可复验：固定条件、断言、实验边界、参考来源。
- 独立运行：先 CPU、再考虑硬件；不要把合成模型结果表述为生产性能。
- 依赖复用：AI Foundations、Deep Learning Studio、LLM Studio、Post-Training Studio 与 AI Infra Studio 共用已锁定的 Slidev 工具链；Math Studio 保留其当前统一网页部署。

## 统一在线学习站点

在完整仓库的 courses/math-for-programmers/slides 目录运行 npm ci、npm run build:site、npm run preview:site，打开本地 learning-path.html。六门课程共享阅读页面、Python/Wasm 和本地下载；统一构建同时生成六门 Slidev 课件，保留数学原有 /slides/ 路径，其他课程使用 /decks/<模块>/。课件和阅读页互链；11 讲 PyTorch CPU 与真实 GPU/集群实验仍需要本地或授权环境。Cloudflare 发布须由现有 Worker 的授权维护者执行，不把构建或 dry-run 当作已上线。

## 在线编程题库与本地学习记录

统一站点的 `practice.html`（从 `learning-path.html` 进入）提供四个 AI 模块的 24 个核心知识点、72 道 L1/L2/L3 编程题及 360 组公开确定性测试。

| 模块 | 核心知识点 | 三级题目 |
| --- | ---: | ---: |
| Deep Learning | 2 | 6 |
| LLM Studio | 4 | 12 |
| Post-Training | 8 | 24 |
| AI Infra | 10 | 30 |
| 合计 | 24 | 72 |

学习步骤：

1. 按课程顺序学习 Slidev、阅读原理并运行 Notebook 或浏览器实验。
2. 打开核心编程题库，先完成 L1，再练习 L2 和 L3。L1 位于对应课程页；L2/L3 有独立练习页面。
3. 修改填空代码并点击「运行自测」，查看每组公开测试结果；按提示修正错误，直到全部通过。
4. 可下载当前 Python 代码（包含公开测试）进行本地练习。原本需要 PyTorch 的 Notebook 仍在本地环境执行，不会被标准库自测替代。

自测记录与练习草稿保存在当前浏览器、当前站点 origin 的 LocalStorage（不同协议、主机、端口之间不共享）。独立题目 ID 区分课程、课次和难度。刷新或返回题目可恢复草稿；重置练习只清除当前题目的草稿，不删除答题记录。例程模式中的临时代码不属于跨页面持久化草稿。请勿输入密钥、个人信息或其他敏感数据；需要长期保留的代码请下载备份。浏览器隐私模式、清除站点数据、存储配额不足等可能使记录不可用。

公开自测是自主学习反馈，不是安全考试或正式能力认证。标准库算例不能代替真实训练、GPU/NCCL 性能、生产调度或隔离验收。当前不承诺账号同步或云备份。部署与发布状态以当前主干、CI 和有权限维护者的实际发布证据为准。

维护者可通过生成的 `practice-manifest.json` 查看题目 ID 与链接（不含学习者数据）；全量浏览器门禁按 72 道题逐题检查初始代码、典型错误、参考实现、下载及持久化，共 216 次判题运行。
