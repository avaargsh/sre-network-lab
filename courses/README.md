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
| 6 | AI Infra Studio（第一阶段） | 8 讲：GPU、CUDA、访存、Roofline、精度、显存、DDP 与 TP | [课程](ai-infra/README.md) |
| 并行实践 | SRE 网络实验 | 7 天环境与证据化排查；仅授权隔离环境 | [学习手册](../docs/learning-path/README.md) |

六个模块当前共 78 讲。AI Infra 第一阶段为 8 讲，后续 10 讲仍在规划，不计入已实现课程。已有网络实验保持独立，不要求为数学及模型实验操作集群。

## 授课原则

- 一课一个重点：问题、图解、公式、最小代码、预测、实测、口述。
- 可复验：固定条件、断言、实验边界、参考来源。
- 独立运行：先 CPU、再考虑硬件；不要把合成模型结果表述为生产性能。
- 依赖复用：AI Foundations、Deep Learning Studio、LLM Studio 、Post-Training Studio 与 AI Infra Studio 共用已锁定的 Slidev 工具链；Math Studio 保留其当前统一网页部署。
