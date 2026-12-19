# 第 08 讲｜Agentic RAG：快速回答与智能推理

**课时：3 小时。**

## 教学目标
掌握快速路径、慢速检索循环、评估、有限预算和证据不足兜底。

## 原理（25 分钟）
经典 RAG 固定 retrieve→generate；Agentic RAG 根据评估决定改写、拆解、再检索或停止。单纯非空不等于证据充分，生产需要质量分数和引用蕴含验证。

## 架构与数据流（20 分钟）
retrieve→grade→answer / rewrite→retrieve；重试预算耗尽→fallback。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.rag '年假' --agentic
python -m unittest discover -s tests -p test_labs.py -v
```

## 学员实操（50 分钟）
正常问题走一次检索；测试注入空检索观察两次上限。将确定性 rewrite 替换为模型结构化查询改写；将非空判定替换为相关性与逐段证据判定；加入拆解并行检索及合并。

## 故障演练（30 分钟）与验收（15 分钟）
快问一次，空结果不超过两次；故障与低质量分别记录。构建同一数据集比较经典与 agentic：准确率、引用准确率、召回次数、P95 延迟、token。

## 口述复盘（15 分钟）
为什么检索次数增加可能降低效果？如何证明改写提升而不是碰巧命中？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 增量实战
执行 `python -m labs.evaluate`，对 24 条固定合成问题分别走 classic 与 agentic，比较 48 条状态及引用；特别观察多意图缺一库、拒绝、空检索和 grade 拒绝。grade/rewrite_query 是可替换契约而非真实模型评估。

## 当前边界
首轮仅 bounded retry 原型，不声称真实智能推理、分段兜底或真实评测性能通过。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/08-agentic-rag.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 08`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 08`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 08 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
