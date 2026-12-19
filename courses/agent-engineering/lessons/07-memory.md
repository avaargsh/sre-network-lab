# 第 07 讲｜短期记忆、长期记忆与 SQLite/PostgreSQL

**课时：3 小时。**

## 教学目标
独立解释 checkpoint 线程状态与跨会话用户记忆，并演练重启恢复。

## 原理（25 分钟）
Checkpointer 保存图状态与位置，thread_id 选中该线程；长期记忆按可信用户和命名空间保存。SQLite 本机教学，PostgreSQL 面向多进程服务时需配置连接池、事务、授权、数据保留与迁移。

## 架构与数据流（20 分钟）
线程 A→Checkpoint；线程 B→独立 Checkpoint；user-id→长期偏好表。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.persistence memory --thread memory-a --message 'SRE'
python -m labs.persistence memory --thread memory-a --message '继续'
python -m labs.persistence memory --thread memory-b --message '独立会话'
```

## 学员实操（50 分钟）
退出进程后使用同一 thread ID 再运行，观察历史保留；不同 thread 不复用；测试 save_preference/load_preference 跨调用。扩展 PostgreSQL：按官方 PostgresSaver / PostgresStore 安装与 setup 指南在独立数据库运行并验证恢复、并发与用户隔离。

## 故障演练（30 分钟）与验收（15 分钟）
同线程重启恢复，另一线程无旧消息；同用户长期偏好可读取，不同用户隔离。设计消息裁剪和删除策略，不把无限历史直接发送模型。

## 口述复盘（15 分钟）
Checkpoint 与 Store 的本质区别？thread ID 为什么不能作为身份认证？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 增量实战
按 [PostgreSQL 实验](../POSTGRES-LAB.md) 执行独立数据库检查，并比较 SQLite 与 PostgreSQL checkpoint、Store、跨用户和跨会话边界。

## 当前边界
SQLite checkpoint 和偏好表真实运行；PostgreSQL 独立实际服务验收门禁已实现，结果以对应 job 为准。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/07-memory.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 07`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 07`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 07 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
