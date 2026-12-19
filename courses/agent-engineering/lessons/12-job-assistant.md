# 第 12 讲｜项目实战：职位推荐助手

**课时：3 小时。**

## 教学目标
实现画像澄清、硬门槛、可复算评分、技能差距建议及长期记忆设计。

## 原理（25 分钟）
岗位筛选先执行真实硬约束，再按软指标计算分数；分数不是录用概率。用户偏好需可修正、可删除；职位信息要标注来源及更新时间。

## 架构与数据流（20 分钟）
用户→画像→缺项追问→职位筛选→评分排序→技能差距→建议。

## 演示（25 分钟）
在课程根目录激活虚拟环境：
```bash
python -m labs.capstones
python -m unittest discover -s tests -p test_projects.py -v
python -m labs.evaluate_projects
```

## 增量实战
按 [综合项目 API 实验](../PROJECTS-LAB.md) 运行真实 FastAPI 进程，以实际 HTTP 请求、重启和 SSE 检查状态。

## 学员实操（50 分钟）
构造合成岗位与画像，逐步补 role/city/degree；先校验学历硬要求。权重：技能35、经验25、职责20、学历证书10、偏好10；测试全 80 得 80，满分但学历不满足仍排除。扩展 profile 与第 07 讲记忆、实际岗位检索和可解释特征提取。建立 30 条测试样本。

## 故障演练（30 分钟）与验收（15 分钟）
信息不足不排名，硬门槛不被高分覆盖，排序与分数可复算；禁止虚构真实职位。记录匹配原因与技能差距。

## 口述复盘（15 分钟）
为什么重要硬约束不能只作为加权项？如何衡量推荐结果，而非只验证评分函数？

按 [验收报告](../EVIDENCE.md) 记录，不将未运行项目标为 PASS。

## 当前边界
确定性合成评分，30 条岗位回归；真实 API 多轮及明确授权偏好持久化已实现。真实岗位和招聘预测不在验收范围。

[返回课程导航](../README.md)

## 学生独立练习

[本课可执行 Notebook](../notebooks/12-job-assistant.ipynb) · [学习与评分指南](../LEARNING-GUIDE.md)。先完成预测和故障实验，再修改 `practice/student.py`，从课程根目录运行 `python -m practice.check --lesson 12`。

## 排障专项

先阅读 [故障任务表](../INCIDENT-LABS.md)，运行 `python -m labs.incidents --lesson 12`，提交两条竞争假设和实际证据后，运行 `python -m labs.incidents --lesson 12 --stage recovery` 对照验证；填写 [工作单](../INCIDENT-WORKSHEET.md)。
