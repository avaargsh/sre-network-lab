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
