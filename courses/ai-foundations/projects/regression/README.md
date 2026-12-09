# AI Foundations 综合项目：从数据到可信回归评估

目标：把第 07 讲的线性回归和风险度量变成可复现的小型机器学习工程。只使用合成数据和 Python 标准库；不需要账号、网络、GPU 或第三方依赖。建议 60–90 分钟。

## 阶段任务

1. 阅读第 07 讲；手算两点的直线和残差。
2. 完成 starter.py 的 fit 和 mse。目标函数为 mean((wx+b-y)^2)+lambda*w^2，截距不惩罚；常量 x 且 lambda=0 时选择 w=0。拒绝空数据、非有限数字及负正则参数。
3. 固定 8/3/3 条训练、验证、测试样本。仅在训练集拟合候选 lambda=0、0.1、1，在验证集选最小 MSE（相同误差选较小 lambda），最后只对所选模型计算测试 MSE。
4. 用训练集目标均值建立常数基线。比较测试 MSE，不用测试结果调整参数。
5. 输出与参考实现相同字段的 JSON 报告：schema、data_kind、split_counts、selected_lambda、model、validation_mse、test_mse、baseline_test_mse。

## 运行和验收

在当前目录运行：

```bash
python3 starter.py
python3 reference.py
```

从仓库根目录执行参考实现的回归测试：

```bash
python3 -m unittest discover -s tests -p 'test_ai_foundations_capstone.py' -v
```

测试验证已知直线、常量特征、正则缩小斜率、非法输入、测试集变化不影响超参数选择、固定报告及基线比较。先独立实现 starter，再比较参考报告；仓库测试针对 reference，不是对学习者的隐藏考试。

交付：完成的 Python 文件、JSON 报告、解释正则与基线的 60 秒录音或文字，以及测试集与验证集的区别。数据集为固定小型外推算例，不代表实际机器学习泛化、统计显著性或生产预测性能。
