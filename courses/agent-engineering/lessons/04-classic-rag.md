# 第 04 讲｜经典 RAG 线性流水线

**课时：3 小时。**

## 教学目标
掌握知识检索、上下文构造、空结果兜底和引用回链。

## 原理（25 分钟）
RAG 先找证据再生成。召回率决定潜在上下文，相关性与 token 预算决定实际输入。每个引用必须与检索结果标识对应；合法引用 ID 不等价于文本蕴含。

## 架构与数据流（20 分钟）
query → classify/allowlist → retrieve → answer 或 fallback → END。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.rag '年假'
python -m unittest discover -s tests -p test_labs.py -v
```

## 学员实操（50 分钟）
检查 fixture_search 和 Evidence 字段；将 build_rag(route=False) 绑定单个已授权 KB，观察空结果。给检索返回重复片段，扩展去重、top-k 和上下文长度限制；让模型故意引用不存在的 ID。

## 故障演练（30 分钟）与验收（15 分钟）
无证据不调用生成；未知引用返回 unverified。接口失败与无结果不同；不会读取未授权知识。给出来源 ID，逐句人工核对原文。

## 口述复盘（15 分钟）
检索和生成分别要如何评估？为什么 HTTP 200 不代表有可用的检索结果？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 当前边界
默认简单关键词规则、模板摘要；真实向量/Rerank 和引用语义验证尚未执行。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/04-classic-rag.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 04`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 04`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 04 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
