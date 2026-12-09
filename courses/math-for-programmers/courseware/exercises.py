"""Public, deterministic self-checks. Not secure exams or certification."""
from html import escape

def make(title,task,hint,signature,starter,solution,wrong,cases):
    # Case data is authored, not generated from learner input.
    checks=(
        "\n# Public teaching tests (not hidden or tamper-resistant)\n"
        "import math as _practice_math\n"
        f"_practice_cases = {cases!r}\n"
        "_practice_failures = []\n"
        "for _name, _args, _expected in _practice_cases:\n"
        "    try:\n"
        f"        _actual = {signature}(*_args)\n"
        "        if isinstance(_expected, float):\n"
        "            _ok = isinstance(_actual, (int, float)) and _practice_math.isclose(_actual, _expected, rel_tol=1e-9, abs_tol=1e-12)\n"
        "        else:\n"
        "            _ok = _actual == _expected\n"
        "        if not _ok:\n"
        "            raise AssertionError(f'期望 {_expected!r}，实际 {_actual!r}')\n"
        "        print(f'PASS: {_name}')\n"
        "    except Exception as _err:\n"
        "        _practice_failures.append(_name)\n"
        "        print(f'FAIL: {_name}: {_err}')\n"
        "print(f'通过 {len(_practice_cases)-len(_practice_failures)}/{len(_practice_cases)}')\n"
        "if _practice_failures:\n"
        "    raise AssertionError('请修改代码并重新判题')\n"
    )
    return dict(title=title,task=task,hint=hint,starter=starter,solution=solution,wrong=wrong,cases=cases,checks=checks)

EXERCISES={
    ("llm-studio",12):make(
        "请求级延迟指标",
        "实现 latency(arrival, first, end, tokens)。返回 (TTFT, E2E, TPOT)；只有一个输出 token 时，TPOT 为 None。输入均为有效非负离散时刻。",
        "TTFT 和 E2E 都从到达时刻开始；TPOT 只考虑首 token 之后的间隔。",
        "latency",
        "def latency(arrival, first, end, tokens):\n    # TODO: 返回三个指标\n    raise NotImplementedError\n",
        "def latency(arrival, first, end, tokens):\n    return first-arrival, end-arrival, (end-first)/(tokens-1) if tokens>1 else None\n",
        "def latency(arrival, first, end, tokens):\n    return first, end, (end-first)/tokens\n",
        [("原课程 A 请求",(0,5,9,5),(5,9,1.0)),("连续批 C 请求",(1,4,5,2),(3,4,1.0)),("静态批 C 请求",(1,11,12,2),(10,11,1.0)),("单 token",(2,7,7,1),(5,5,None)),("非单位 decode 间隔",(3,5,11,4),(2,8,2.0))]
    ),
    ("ai-infra",7):make(
        "跨 Rank 全局梯度均值",
        "实现 global_grad(sums, counts)，输入每个 rank 的梯度和及正样本数；返回全局有效样本平均梯度。",
        "先聚合分子和分母，不能把不同样本数的局部均值直接等权平均。",
        "global_grad",
        "def global_grad(sums, counts):\n    # TODO: 正确归一化\n    raise NotImplementedError\n",
        "def global_grad(sums, counts):\n    return sum(sums)/sum(counts)\n",
        "def global_grad(sums, counts):\n    return sum(s/n for s,n in zip(sums,counts))/len(sums)\n",
        [("原 Notebook 不等样本数",([-4,36],[1,3]),8.0),("等样本数",([4,28],[2,2]),8.0),("三个 rank",([2,6,-4],[1,3,2]),2/3),("单 rank",([9],[3]),3.0),("负梯度",([-12,0],[3,1]),-3.0)]
    ),
    ("post-training",7):make(
        "REINFORCE 单样本梯度估计",
        "实现 estimate(action, p, baseline)。动作 0/1，奖励等于动作；p 是动作 1 的概率。返回该动作的策略梯度估计。",
        "Bernoulli score 是 action-p；奖励减去动作无关的 baseline，再乘 score。",
        "estimate",
        "def estimate(action, p, baseline):\n    # TODO: 构造梯度估计量\n    raise NotImplementedError\n",
        "def estimate(action, p, baseline):\n    return (action-baseline)*(action-p)\n",
        "def estimate(action, p, baseline):\n    return action*(action-p)\n",
        [("无基线动作0",(0,.5,0),0.0),("无基线动作1",(1,.5,0),.5),("零方差基线动作0",(0,.5,.5),.25),("零方差基线动作1",(1,.5,.5),.25),("偏置概率与负估计",(1,.8,1.5),-.1)]
    )
}

EXERCISES.update({
    ("ai-infra",4):make(
        "Roofline 理论吞吐上界",
        "实现 roofline(m, n, k, b, peak, bw)。输入正整数矩阵维度和每元素字节数、正数峰值 TFLOP/s 与带宽 GB/s。假设 A/B 各读一次、C 写一次且不读旧 C，返回理论上界 TFLOP/s。",
        "F=2*m*n*k，Q=(m*k+k*n+m*n)*b；带宽乘算术强度后除以 1000，再与峰值取较小值。",
        "roofline",
        "def roofline(m, n, k, b, peak, bw):\n    # TODO: 统一单位并计算上界\n    raise NotImplementedError\n",
        "def roofline(m, n, k, b, peak, bw):\n    intensity = 2*m*n*k / ((m*k+k*n+m*n)*b)\n    return min(peak, bw*intensity/1000)\n",
        "def roofline(m, n, k, b, peak, bw):\n    intensity = 2*m*n*k / ((m*k+k*n+m*n)*b)\n    return min(peak, bw*intensity)\n",
        [("计算受限",(1024,1024,1024,2,100,1000),100.0),
         ("小矩阵带宽受限",(2,2,2,2,100,1000),2/3),
         ("FP32 流量翻倍",(2,2,2,4,100,1000),1/3),
         ("交点",(3,3,3,2,1,1000),1.0),
         ("非方阵",(1,2,4,2,100,500),2/7)]
    ),
    ("ai-infra",6):make(
        "单 Rank Adam 训练显存预算",
        "实现 budget(params, grad_bytes, master, activation_gib, extra_gib)。params 为非负整数参数个数，grad_bytes 为 2 或 4，master 为是否保留 FP32 master 权重；BF16 权重 2 B，Adam m/v 各 4 B。返回加上非负激活与额外预算后的 GiB。",
        "按字节汇总每参数持久状态，除以 2**30，再加已用 GiB 表示的两项预算。此结果不是实测峰值。",
        "budget",
        "def budget(params, grad_bytes, master, activation_gib, extra_gib):\n    # TODO: 分项账本和单位转换\n    raise NotImplementedError\n",
        "def budget(params, grad_bytes, master, activation_gib, extra_gib):\n    persistent = params*(2+grad_bytes+8+(4 if master else 0))\n    return persistent/2**30 + activation_gib + extra_gib\n",
        "def budget(params, grad_bytes, master, activation_gib, extra_gib):\n    return params*(2+grad_bytes+8+(4 if master else 0))/10**9 + activation_gib + extra_gib\n",
        [("默认 7B",(7_000_000_000,2,True,0,0),112_000_000_000/2**30),
         ("无 master",(2**30,2,False,0,0),12.0),
         ("FP32 梯度",(2**30,4,True,0,0),18.0),
         ("激活与额外预算",(2**30,2,True,2,1),19.0),
         ("零参数",(0,2,False,0.5,1),1.5)]
    ),
    ("ai-infra",13):make(
        "Paged KV 块容量接纳",
        "实现 admit(prompt, reserve, free_blocks)。输入非负整数 prompt/reserve token 数和空闲块数；每块 16 tokens。容量足够时返回 (需要块数, 剩余块数)，不足返回 None。零 token 需要零块。只计算教学账本，不分配真实 GPU 显存。",
        "先把 prompt 与生成预留相加，向上取整；一次比较总需求和空闲块数，不允许部分接纳。",
        "admit",
        "def admit(prompt, reserve, free_blocks):\n    # TODO: 计算需要块数并判断容量\n    raise NotImplementedError\n",
        "def admit(prompt, reserve, free_blocks):\n    need = (prompt+reserve+15)//16\n    return (need, free_blocks-need) if need <= free_blocks else None\n",
        "def admit(prompt, reserve, free_blocks):\n    need = (prompt+reserve)//16\n    return (need, free_blocks-need) if need <= free_blocks else None\n",
        [("33 tokens",(33,0,8),(3,5)),
         ("预留生成",(33,32,8),(5,3)),
         ("恰好填满",(64,16,5),(5,0)),
         ("容量不足",(16,1,1),None),
         ("零 token",(0,0,0),(0,0))]
    ),
})

def get_exercise(course,number):
    return EXERCISES.get((course,number))

def practice_controls(exercise):
    if exercise is None:
        return ""
    h=escape
    return f'''<section class="practice-choice">
<label>学习模式<select data-python-mode aria-label="Python 学习模式"><option value="example">完整实验</option><option value="practice">编程填空与自测</option></select></label>
<div data-python-practice hidden><h3>{h(exercise["title"])}</h3><p>{h(exercise["task"])}</p>
<details><summary>查看提示</summary><p>{h(exercise["hint"])}</p></details>
<p class="muted">运行公开测试，反馈每组输入的通过或失败。只供学习自测，不是防作弊考试或服务端认证。切换模式保留本次页面的两个编辑草稿。</p></div>
<textarea hidden data-python-starter>{h(exercise["starter"])}</textarea>
<textarea hidden data-python-checks>{h(exercise["checks"])}</textarea>
</section>'''
