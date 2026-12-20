# 第 02 讲｜WeKnora 部署、检索 API 与故障排查

**课时：3 小时。**

## 教学目标
完成独立 WeKnora 环境建库、文档解析、知识检索、问答和检索调优；区分接口错误、索引未就绪与有效空检索。

## 原理（25 分钟）
文档解析→Chunk→Embedding/关键词索引→混合召回→Rerank→上下文。检索与问答不同：knowledge-search 返回片段而非生成文字；hybrid-search 可用于分析底层召回。

## 架构与数据流（20 分钟）
授权测试环境：访问官方 release 和安装文档，固定版本及配置；Docker Compose 启动核心服务，检查 docker compose ps/logs、后端 /health；准备 Chat 与 Embedding 模型，上传只含合成数据的文档并等待解析成功。不要直接暴露公网。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m unittest discover -s tests -p test_labs.py -v
# 仅在隔离环境完成配置后：
python -m labs.clients --live '年假'
```

## 学员实操（50 分钟）
在 UI 创建知识库，记录 KB ID 与 API Key（不提交）；调用 POST /api/v1/knowledge-search，X-API-Key 认证，body query 与 knowledge_base_ids；验证 data 中 ID、文档标题、content、knowledge_base_id。用 UI 或官方 SSE knowledge-chat/:session_id 对比问答，保存脱敏响应。对比 match_count、阈值和 rerank 设置（版本支持时）。

## 故障演练（30 分钟）与验收（15 分钟）
检查 401/403、连接失败、无效 JSON、空 data、跨库返回；对照原始文档、解析状态和召回结果；记录一次正常请求、一次负例和恢复证据。

## 口述复盘（15 分钟）
为什么文档已经上传仍可能搜不到？如何区分召回、重排与生成的问题？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 增量实战
执行 [真实服务联调门禁](../LIVE-LAB.md) 中的 retrieval、SSE、参数对比；本机 HTTP/SSE 负例测试已实现。

## 当前边界
已通过本机合成 HTTP 服务的真实传输与 SSE 协议测试；真实 WeKnora 部署/问答/SSE/重排尚未验收。参考 https://github.com/Tencent/WeKnora/blob/main/website-docs/04-api/02-api-chat.md 。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/02-weknora.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 02`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 02`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 02 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
