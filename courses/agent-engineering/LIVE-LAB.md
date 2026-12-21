# P1 现场实验：WeKnora + 模型 + RAG 的真实联调门禁

本章需要教师/学员提供**授权的独立测试环境、合成文档、可用模型 API 和独立测试会话**。单独运行真实接口，不依赖默认 fixture；实际部署未执行前为 NOT_RUN。

## 1. 部署与准备

- 查阅 [WeKnora 官方项目](https://github.com/Tencent/WeKnora)、[API 总览](https://github.com/Tencent/WeKnora/blob/main/website-docs/04-api/01-api-overview.md)、[会话/聊天 API](https://github.com/Tencent/WeKnora/blob/main/website-docs/04-api/02-api-chat.md)；选择已发布、批准使用且具备本文能力的 tag，记录确切 tag、commit、镜像及版本，不直接部署浮动 main/latest。
- 在独立 Linux VM 或测试主机，按该 release 的 Compose 安装说明 clone、配置 .env 与模型，执行 Compose pull/up；用 docker compose ps、docker compose logs 和后端 /health 确认服务。不得复用生产数据卷、生产租户或公开暴露未授权 API。
- 使用 UI 建立独立知识库，上传 `fixtures/knowledge.json` 中选定的一条合成制度（建议保存为 UTF-8 文本），确认解析/Embedding/索引完成。记录 KB、命中片段 ID、文档及版本。ID 必须人工对照原文，不是猜测值。
- 建立仅有 retrieve 权限的测试 API Key。若执行聊天 SSE，在该独立测试环境使用有 chat 权限的 Key 与预先建立的可丢弃会话。使用支持 Chat Completions、json_schema 和 function calling 的模型（不同兼容模型能力不同）。

## 2. 运行分层验证

凭证在 shell 环境中设置，不在命令行明文传入、不要提交 .env。现有 `.env.example` 列出名称。运行时不要打开 shell xtrace。

```bash
# 完成 .venv 安装之后；从课程目录执行
python -m unittest discover -s tests -v
python -m labs.evaluate

# 必须由你填入实际、已核对的合成片段 ID。仅知识检索。
python -m labs.live_verify --live --query '年假如何申请？' --expected-id "$EXPECTED_CHUNK_ID"

# 显式增加检索参数对比和已验证为空的负例（按实际库选择问题）。
python -m labs.live_verify --live --query '年假如何申请？' --expected-id "$EXPECTED_CHUNK_ID" --compare --negative-query "$EMPTY_TEST_QUERY"

# 完整验证：显式允许模型和已有测试会话；--chat 将在该会话写入对话历史。
python -m labs.live_verify --live --query '年假如何申请？' --expected-id "$EXPECTED_CHUNK_ID" --compare --negative-query "$EMPTY_TEST_QUERY" --model --chat
```

exit 0：全部阶段通过；exit 1：至少一阶段失败；exit 2：部分通过或参数/配置不足。脚本不输出密钥、用户问题、检索正文、真实资源 ID 或会话 ID，但仍需人工核对报告再分享。完整结果不等于业务正确性或生产可用性。SSE 终止验证依据 response_type=complete 且 done=true；中间 answer done=true 不算整轮完成；error、断流、截断均失败。读取有大小、事件数、socket timeout 防护；不是断点续传或全局请求 deadline。

## 3. 故障定位与验收

| 故障 | 证据与修复 |
| --- | --- |
| 403 | 确认 Key 的 retrieve/chat 能力和知识库/会话归属；不得扩权作为默认绕过 |
| 429 | 检查上游限流、配额、模型并发；停止压力，不自动放大重试 |
| 200 但 data 为空 | 检查解析、索引、KB 范围、召回参数及 rerank outcome；不是 API 运行失败 |
| HTTP 200 但 SSE 未 complete | 检查流事件、代理缓冲/超时与模型错误；不能把已有部分回答标为成功 |
| 模型返回伪造引用或 refusal | 确认 schema 支持、输入证据与模型 finish_reason；严格拒绝无效引用 |
| 工具调用错误 | 检查 tools schema、tool_call_id、arguments、finish_reason 和工具回传；未知工具不执行 |
| 返回 ID 合法但答案不符 | 人工逐句核对原文；当前结构化校验并非语义蕴含评测 |

每阶段至少保留版本、测试范围、输入类别、脱敏状态与耗时。对比 rerank 开关只是观察，不以一个问题证明准确率提升。

## 4. 教师演示要点

先在本地 loopback 测试执行 403/429、非法 JSON、SSE 截断、结构化输出、工具调用回传；再在授权环境重复测试。loopback 请求与解析代码是真实执行，远端协作者是合成 HTTP 服务，不是 WeKnora 或真实 LLM。缺失真实服务时报告 PARTIAL/NOT_RUN。

[返回课程](README.md)
