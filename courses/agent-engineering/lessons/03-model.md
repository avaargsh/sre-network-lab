# 第 03 讲｜OpenAI 兼容模型与搜索总结

**课时：3 小时。**

## 教学目标
掌握 Prompt、消息结构、上下文、模型抽象、超时及结构化输出的边界。

## 原理（25 分钟）
模型作为节点，不拥有控制流和权限；将问题与检索片段作为数据交给模型。提示词不能代替授权及验证；上下文窗口限制输入。模型响应需检查 choices、content 或结构化 schema。

## 架构与数据流（20 分钟）
query → evidence → prompt/messages → model → 引用检查。输入和输出分开记录。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.rag '年假'
# 在授权隔离服务配置环境变量后：
python -m labs.rag '年假' --live
```

## 学员实操（50 分钟）
分别使用 fixture_summary 与 OpenAICompatible；配置 MODEL_BASE_URL、MODEL_NAME、MODEL_API_KEY；比较相同检索证据、不同模型输出。练习增加 JSON schema 结构化摘要、Token/延迟记录、SSE 解析及有界重试。

## 故障演练（30 分钟）与验收（15 分钟）
模拟空回复、错误 envelope、超时、伪造引用；应明确不可用或待复核，不 silently successful。记录真实 API 请求前先确认授权，不上传私密数据。

## 口述复盘（15 分钟）
模型不理解业务制度时，为什么提高 temperature 解决不了问题？如何区分模型超时和检索超时？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 增量实战
扩展实验 `OpenAICompatible.structured_summary()`：要求 json_schema，验证 finish_reason、JSON 对象和引用 ID。见 [联调门禁](../LIVE-LAB.md)。

## 当前边界
已实现结构化输出与函数调用真实 HTTP 协议测试（本机合成服务）；真实模型流式输出仍待现场实验。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/03-model.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 03`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 03`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 03 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
