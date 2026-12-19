# 本轮验证记录（第二阶段）

环境：Python 3.12；LangGraph 1.3.5；SQLite checkpoint 3.2.0；PostgreSQL checkpoint 3.3.0、psycopg 3.3.10。真实 PostgreSQL 16.2 采用本机临时包内二进制与一次性集群，使用 127.0.0.1 + SCRAM 密码；无 Docker、无生产数据。

| 命令 / 证据 | 结果 | 边界 |
|---|---|---|
| python -m unittest discover -s tests -v | 30 tests PASS | 真实 LangGraph、SQLite、loopback HTTP/SSE、合成 HTTP 协作者 |
| python -m labs.evaluate | 48/48 PASS | 24 条固定合成问题 × classic/agentic；流程状态、引用 ID |
| AGENT_LAB_PG_DSN（一次性库） python -m unittest discover -s integration -p test_postgres.py -v | 2/2 PASS | 真实 PostgreSQL 16.2 + 独立 Python 子进程、Store、审批恢复、合成 SQLite 副作用 |
| Markdown 内部课程链接核对 | PASS | 本课程 |
| 实际 WeKnora / 外部 LLM | NOT_RUN | 需要授权测试服务、模型与合成知识库 |
| 生产身份认证、数据库 RLS、真实副作用、数据库故障恢复 | NOT_RUN | 不由命名空间、进程重连或课堂例程证明 |

本机 Unix socket 初次启动被环境拒绝；改为仅 loopback TCP 的临时集群后通过。另一次重跑开始时发现执行会话结束即停止后台服务；在同一个执行会话启动新的真实 PostgreSQL、运行测试、退出前停止数据库，最终通过。没有修改生产配置。

CI 增加独立 postgres:16 job；以 GitHub 当前提交实际检查为准。真实服务联调见 [LIVE-LAB.md](LIVE-LAB.md)。

# 第三阶段：综合项目 API（本轮）

环境：Python 3.12、LangGraph 1.3.5、FastAPI 0.168.3、Uvicorn 0.58.0；独立锁文件；真实本地 TCP、SQLite 持久化；仅合成业务规则与测试身份。

| 命令 / 证据 | 结果 | 边界 |
|---|---|---|
| python -m unittest discover -s tests -v | 37/37 PASS | 原有课程回归，加领域、状态、评分、偏好与轮次测试 |
| python -m labs.evaluate_projects | 政务 50/50、职位 30/30 PASS | 固定合成用例；政策有效期与辖区、硬条件、分数排序 |
| python -m unittest discover -s integration -p test_project_api.py -v | 3/3 PASS | 真 Uvicorn 子进程 + HTTP、重启、SSE、401/404/409/422、同 revision 并发一成功一拒绝 |
| 内部 Markdown 链接 | PASS | 本课程 |
| 真实外部模型、真实政务/职位库、真实身份系统、多 worker 恢复 | NOT_RUN | 无真实业务数据、未部署公网 |

上一提交的 17 项 GitHub Actions 成功（含 PostgreSQL），Cloudflare Workers Builds: lab 失败；GitHub check 输出仅含 Cloudflare build ID，未读取远端构建日志、未修改 Worker 构建配置。新提交的实际状态以对应 CI 为准。

# 第四阶段：学生学习质量工具（P5）

| 命令 / 证据 | 本轮结果 | 验证边界 |
|---|---|---|
| python -m unittest discover -s tests -v | 40/40 PASS | 原有 37 项 + 学习评测器参考解、错误实现、输入变异检查 |
| python -m practice.check --reference | 48/48 PASS | 12 题 × 4 项公开检查；参考答案而非学生成绩 |
| python -m practice.check --lesson 01 | 0/4，退出码 1（预期） | 学生 starter 尚未填写；失败反馈确实可见 |
| python scripts/run_notebooks.py --python-cells | 12/12 PASS | 每课新 Python 进程、真实源码及断言、无外部模型；不是 Jupyter 内核执行 |
| python scripts/run_notebooks.py | BLOCKED 本地 | 环境限制 ZeroMQ 网络接口/IPC，内核未能启动；新增 GitHub CI 执行真实内核，待最新提交结果 |
| 真实学生课堂表现、保持率 | NOT_RUN | 需教师现场与匿名记录，不能由参考测试推断 |

Notebook 依赖单独锁定；不提交运行输出。没有新增真实 API 调用、真实业务数据、个人资料或 Worker 部署改动。

# 第五阶段：生产排障思维专项（P6）

| 命令 / 证据 | 本轮结果 | 边界 |
|---|---|---|
| python -m unittest discover -s tests -p test_incidents.py -v | 12/12 PASS | 每课独立断言 incident/recovery 两个对照，另重复运行检查确定性；真实 LangGraph、loopback HTTP、SQLite，合成业务与模拟模型/检索/研究协作者 |
| python -m unittest discover -s tests -v | 52/52 PASS | P5 的 40 项加 12 项新故障回放 |
| python -m labs.evaluate | 48/48 PASS | 固定合成 RAG 回归 |
| python -m labs.evaluate_projects | 政务 50/50、职位 30/30 PASS | 合成数据 |
| python -m practice.check --reference | 48/48 PASS | 公开参考练习，不代表学生成绩 |
| python scripts/run_notebooks.py --python-cells | 12/12 PASS | 本地纯 Python 单元；真实内核仍由 GitHub CI 验证 |
| Markdown 内部链接 | PASS | 课程范围 |
| 真人课堂、外部真实 WeKnora/模型、线上故障 | NOT_RUN | 禁止根据合成演练宣称生产验收 |

此前 V0.4 对应 e4bd437 的 GitHub Agent Engineering Studio 四个 jobs 均通过，真实内核日志 12/12；本轮新增场景进入原 labs job，无需额外依赖。最新提交 CI 单独核验。恢复均是隔离环境下改变一个条件的独立对照；拒绝、澄清、冲突和证据不足可能是正确保护，不是缺陷。未修改现有六门公开课程、88 讲站点、Worker 配置或业务实装。

# 第六阶段：统一站点独立进阶入口（P7）

| 命令 / 证据 | 本轮本地结果 | 边界 |
|---|---|---|
| python courses/math-for-programmers/courseware/build.py --output /tmp/sre-courseware | PASS | 原 6 门、88 讲、77 浏览器 Python、11 本地 PyTorch 保持；另生成 12 讲 Agent 进阶目录及阅读页、24 个教学情境 |
| python -m unittest discover -s tests -p test_unified_courseware.py -v | PASS | 原 88 讲阅读/Notebook/运行契约 |
| python -m unittest discover -s tests -p test_agent_courseware.py -v | PASS | 新增目录、12 讲、独立 manifest、双情境真实观测快照、链接、下载包、无浏览器 Python 冒充 |
| python scripts/export_incident_replays.py --check | PASS | 12 讲 × 2 组实际合成回放的快照精确一致，新增 CI 门禁 |
| python -m unittest discover -s tests -v（Agent 课程根目录） | 52/52 PASS | 真实框架、合成服务及独立故障测试 |
| node --check agent-flow.js | PASS | JS 语法；不是浏览器行为验收 |
| agent_browser_check.py（真实 Chromium） | BLOCKED 本地 | 本地 /usr/bin/chromium 包装器指向不存在的 /usr/lib/chromium/chromium；新增统一站点 CI 真实浏览器验证全部 24 路径、移动端、下载与独立进度 |
| 真实外部 WeKnora/模型、真实课堂、Worker 部署 | NOT_RUN | 不把交互式教学回放或自我完成标记视为实验运行、学生评分/认证或生产部署 |

浏览器页面没有外部服务凭据、执行器或云端同步；使用当前站点 origin 的既有命名空间进度存储。静态快照来自本地真实框架和合成协作者的回放，手工教学步骤为示意，不是框架事件日志。上轮 V0.5 的全部 9 个 GitHub Actions workflow 通过；本轮最新 commit 需重新核验。
