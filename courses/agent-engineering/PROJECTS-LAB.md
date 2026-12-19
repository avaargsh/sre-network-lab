# P4 综合案例：可持久化多轮 Agent API

项目从单次函数示例演进到真实 LangGraph + SQLite + FastAPI，所有业务资料、岗位、身份全部虚构。默认无 WeKnora/外部模型请求；不要用真实个人简历或政务办理信息测试。

## 应用架构

```mermaid
flowchart TD
    U[学员 / curl] --> H[FastAPI Bearer 测试身份]
    H --> A[会话归属校验]
    A --> V[期望轮次检查]
    V --> G[LangGraph 合并本轮字段]
    G --> R{应用分支}
    R --> P[政务地区/事项/日期]
    R --> J[求职画像与硬条件]
    P --> E[有效政策片段 / 部分证据 / 澄清]
    J --> K[加权评分 / 缺项追问 / 技能建议]
    E --> C[SQLite checkpoint]
    K --> C
    C --> S[JSON / SSE result + complete]
    H --> M[明确授权的长期求职偏好]
```

- `registry.sqlite`：随机会话 ID、租户/用户/应用绑定、明确保存的求职偏好。
- `checkpoints.sqlite`：LangGraph 当前会话字段、已完成轮次和结果。短期状态可随进程重启恢复。
- 每个 turn 带 `expected_turn`，服务只接受与已完成 revision 相同的请求；重复或者过期 revision 返回 409，先 GET 确认已提交结果。并发由当前单进程锁串行化，不保证多 worker/多机并发；中间 checkpoint 故障返回 409，另行排查，不自动补偿或重放。
- 业务访问仅通过 Bearer token 在服务端映射 tenant/user。外部无法自报 tenant、user 或 thread_id。跨主体访问返回 404。此为合成身份映射而非企业认证、授权系统或 DB RLS。服务绑定 127.0.0.1，单 worker；不公网部署。
- SSE 在 checkpoint 提交后发送 `result`、`complete` 两帧；不是 token 流，也不承诺网络断点续传。断开后 GET session 检查持久化结果。
- 长期偏好只有显式 PUT 才保存，新会话只有 `use_saved_profile:true` 才复制。DELETE 删除偏好，不删除已经复制到旧会话的字段及历史 checkpoint；本课程没有完整数据治理或删除旧会话 API。

## 启动（独立虚拟环境）

```bash
cd courses/agent-engineering
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.app.lock.txt
export AGENT_LAB_APP_DATA="$(mktemp -d)"
export AGENT_LAB_TOKENS_JSON='{"fixture-alpha-token-1234":{"tenant":"demo","user":"alpha"},"fixture-beta-token-12345":{"tenant":"demo","user":"beta"}}'
python -m labs.project_api --port 8088
```

仅使用这些公开合成教学凭证。重启服务时保留同一 AGENT_LAB_APP_DATA 以验证恢复。浏览器可查看本地 OpenAPI /docs。模型和知识库不在此 API 中隐式连接；真实联调请走 [P1](LIVE-LAB.md)。

## 1. 智慧政务客服

在另一个终端用测试身份调用。将响应中的 session_id 复制到变量 SID。

```bash
export BASE=http://127.0.0.1:8088
export TOKEN=fixture-alpha-token-1234
curl -sS -X POST "$BASE/sessions" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"app":"government"}'
# 将上一条返回的 ID 设置到 SID，不是自由指定 thread_id。
curl -sS -X POST "$BASE/sessions/$SID/turn" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"expected_turn":0,"message":"居住证怎么办"}'
curl -NsS -X POST "$BASE/sessions/$SID/stream" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"expected_turn":1,"message":"示例市"}'
curl -sS "$BASE/sessions/$SID" -H "Authorization: Bearer $TOKEN"
```

首次询问返回 clarify；补充地区后使用前一轮主题及固定教学日期 2026-12-19，只输出虚构示例政策和本地来源 ID。可以通过 `fields.as_of` 设置明确日期、`fields.region` 设置不同地区、`fields.topics` 设置明确多事项。多个事项只有部分具备证据时返回 partial，并明确未覆盖事项；不存在的真实城市不答、过期或未来政策不当作当前依据。未授权用户对同一 SID 返回 404。

政策表含有效期、地区、事项、材料和步骤。无真实官方文件；不能复制为办事建议。本例引用是本地合成文件标识，不是真实政策原文。

## 2. 职位推荐助手

新建 jobs 会话，逐步补齐字段（角色、城市、学历、年限、技能），可使用下面一次补齐测试，也支持精确单字段口述回复，例如「SRE」「示例市」「大专」「4年」；复杂自然语言解析是后续模型扩展。每轮 expected_turn 取上轮返回的 turn。

```bash
curl -sS -X POST "$BASE/sessions" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"app":"jobs"}'
# 使用 jobs 返回的 session_id 更新 SID
curl -sS -X POST "$BASE/sessions/$SID/turn" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"expected_turn":0,"message":"推荐岗位"}'
curl -sS -X POST "$BASE/sessions/$SID/turn" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"expected_turn":1,"fields":{"role":"SRE","city":"示例市","degree":"大专","years":4,"skills":["Linux","Kubernetes"],"duties":["排障"],"certs":["CKA"],"min_salary":15}}'
```

该例匹配 job-sre-a，技能差距 Prometheus，软指标 74.33 分：

| 维度 | 得分规则 | 权重 |
|---|---|---:|
| skills | 已有与岗位技能集合交集 / 岗位技能集合 | 35 |
| experience | 年限 / 期望年限，上限 100 | 25 |
| duties | 职责交集 / 岗位职责集合 | 20 |
| credentials | 证书交集 / 期望证书集合，无证书要求为 100 | 10 |
| preferences | 期望薪资未填 50；达到最低期望为 100；只在区间内为 60 | 10 |

硬门槛先过滤角色、城市、学历、最低工作年限与薪资上限。薪资单位为合成示例千元/月，未知职责/证书不推断为已掌握。合成评分不表达录用概率，不应作为真实招聘筛选决策。

偏好保存、查看与删除：

```bash
curl -sS -X PUT "$BASE/preferences/jobs" -H "Authorization: Bearer $TOKEN" \
   -H 'Content-Type: application/json' -d '{"role":"SRE","city":"示例市","degree":"大专","years":4,"skills":["Linux"]}'
curl -sS "$BASE/preferences/jobs" -H "Authorization: Bearer $TOKEN"
curl -sS -X POST "$BASE/sessions" -H "Authorization: Bearer $TOKEN" \
   -H 'Content-Type: application/json' -d '{"app":"jobs","use_saved_profile":true}'
curl -sS -X DELETE "$BASE/preferences/jobs" -H "Authorization: Bearer $TOKEN"
```

## 3. 验收和故障演练

```bash
python -m unittest discover -s tests -v
python -m labs.evaluate_projects
python -m unittest discover -s integration -p test_project_api.py -v
```

| 目标 | 证据 |
|---|---|
| 50 条政务合成样本 | 有效期首末日、历史、未来、不同辖区、缺项、部分覆盖 |
| 30 条职位样本 | 学历、地区、经验、期望薪资、缺项、排序、评分复算 |
| 真实 API 进程恢复 | 真实 TCP HTTP；测试启动并重启 Uvicorn；SQLite 轮次+结果恢复 |
| 权限与失败 | 401、404、422、409；禁止隐式持久化求职偏好，另有跨租户/用户及同 revision 两并发请求只提交一次的测试 |
| SSE | 结果帧与结束帧，恢复后 GET revision；不将部分内容当成功 |
| 可观测性 | 教学验收记录请求状态、revision、来源与结果，不记录 token 或真实个人信息 |

固定样本是业务规则回归，不是语义准确率、性能、实际政策或者真实招聘验收。

[FastAPI 测试文档](https://fastapi.tiangolo.com/tutorial/testing/) · [返回课程](README.md)
