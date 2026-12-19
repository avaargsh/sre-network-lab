# P2 PostgreSQL 持久化实验

真实 PostgreSQL 专项独立于默认 SQLite 与 HTTP fixture 测试，不连接生产数据库。CI 使用一次性 PostgreSQL 16 service；本机同样需要授权的独立测试 DB。初始化将创建 LangGraph checkpoint/store 表，不能在生产库执行。

## 运行流程

```bash
# 独立环境：仅在 Docker 可用时执行；端口限定 localhost。
docker run --name agent-lab-pg --detach --publish 127.0.0.1:55432:5432 \
  -e POSTGRES_USER=agent_lab -e POSTGRES_PASSWORD=fixture-only \
  -e POSTGRES_DB=agent_lab postgres:16
# 等待 pg_isready 后，从课程根目录执行：
python -m pip install -r requirements.postgres.lock.txt
export AGENT_LAB_PG_DSN='postgresql://agent_lab:fixture-only@127.0.0.1:55432/agent_lab?sslmode=disable'
python -m unittest discover -s integration -p test_postgres.py -v
```

密码为一次性课堂示例；其他共享环境使用独立凭证与 TLS。此命令不会自动删除数据库；完成实验后由操作者确认是否停止、删除测试容器或保留现场证据。

## 观察机制

```bash
python -m labs.postgres_lab init --allow-test-db
python -m labs.postgres_lab memory --allow-test-db --tenant demo --user user1 --thread a --value 'first'
python -m labs.postgres_lab remember --allow-test-db --tenant demo --user user1 --value 'SRE'
python -m labs.postgres_lab memory --allow-test-db --tenant demo --user user1 --thread b --value 'new conversation'
python -m labs.postgres_lab memory --allow-test-db --tenant demo --user user2 --thread b --value 'separate account'
python -m labs.postgres_lab forget --allow-test-db --tenant demo --user user1
```

通过 PostgresSaver 和 PostgresStore 分别保存 checkpoint 与偏好，按 tenant/user/thread/purpose 构造确定性线程 ID、按 tenant/user 划分命名空间。实验使用可信测试调用方；哈希、命名空间本身并不是认证、授权或数据库行级隔离，实际服务必须根据认证主体建立上下文并做授权。

测试启动独立 Python 子进程：一次写入、另一次读取；重复相同线程、跨线程读取偏好、跨用户/租户隔离、删除；另外审批等待与跨进程恢复，批准/拒绝、相同操作重复提交、SQLite 合成工单幂等。本机真实 PostgreSQL 16.2 两项集成测试通过，见 [验证记录](VERIFICATION.md)；远端 CI 结论仍以实际 job 为准。

[官方数据库持久化说明](https://docs.langchain.com/oss/python/langgraph/add-memory) · [返回课程](README.md)
