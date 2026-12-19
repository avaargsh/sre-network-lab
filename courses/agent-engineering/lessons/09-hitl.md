# 第 09 讲｜Human-in-the-loop：人工审批与恢复

**课时：3 小时。**

## 教学目标
实现暂停、人工决策、跨进程恢复和副作用去重。

## 原理（25 分钟）
interrupt 持久化中断；Command(resume=...) 唤醒同一 thread；节点恢复时会重新从开始执行，因此审批前不可执行不可重复副作用。审批身份与操作摘要应绑定并独立审计。

## 架构与数据流（20 分钟）
plan→interrupt→approved 执行合成工单 / rejected 终止。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.persistence approval --thread ticket-a
python -m labs.persistence approval --thread ticket-a --resume approved
python -m labs.persistence approval --thread ticket-b
python -m labs.persistence approval --thread ticket-b --resume rejected
```

## 学员实操（50 分钟）
首次运行观察 __interrupt__，退出后恢复；使用 tests 验证不存在 ticket 文件时未执行、重复 operation_id 只产生一条记录。非法审批拒绝；设计审批权限、过期与重放防护。

## 故障演练（30 分钟）与验收（15 分钟）
等待时无副作用；批准后一次，拒绝后零次；跨进程恢复并验证 SQL 记录。

## 口述复盘（15 分钟）
为什么保存执行状态仍无法保证 exactly-once？幂等键由谁生成并校验？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 增量实战
增量实验：[PostgreSQL 跨进程审批恢复](../POSTGRES-LAB.md)。注意工单效果仍为 SQLite 合成本地记录，绝非生产数据库业务事务。

## 当前边界
真实 SQLite/interrupt/Command；只写本地合成工单，非真实审批身份系统。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/09-hitl.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 09`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 09`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 09 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
