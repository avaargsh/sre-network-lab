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

EXERCISES.update({
    ("deep-learning",13):make(
        "因果注意力的标量输出",
        "实现 attend(scores, values, query_index)。scores 为单个 query 已缩放的有限分数，values 为等长标量 value，query_index 是合法的零基位置。仅使用索引不大于 query_index 的 key，返回稳定 Softmax 加权和。",
        "先截取可见分数与 value，减去可见最大分数，再指数化、归一化和加权。",
        "attend",
        "def attend(scores, values, query_index):\n    # TODO: 因果掩码与稳定 Softmax\n    raise NotImplementedError\n",
        "def attend(scores, values, query_index):\n    import math\n    s = scores[:query_index+1]\n    w = [math.exp(x-max(s)) for x in s]\n    return sum(a*b for a,b in zip(w,values))/sum(w)\n",
        "def attend(scores, values, query_index):\n    import math\n    w = [math.exp(x-max(scores)) for x in scores]\n    return sum(a*b for a,b in zip(w,values))/sum(w)\n",
        [("首 token 无未来信息",([0,0],[2,8],0),2.0),
         ("等权",([1,1],[2,8],1),5.0),
         ("大分数稳定性",([1000,1000],[4,8],1),6.0),
         ("未来高分被屏蔽",([0,0,1000],[2,6,99],1),4.0),
         ("非均匀权重",([0,0.6931471805599453],[0,9],1),6.0)]
    ),
    ("deep-learning",14):make(
        "Pre-Norm 首 token 残差分量",
        "实现 residual_component(x, i, eps)。x 为非空有限数值向量，i 为合法下标，eps 大于零。在首 token 只关注自身且 Q/K/V 和输出投影为单位矩阵的教学模型中，返回第一残差 U 的第 i 分量。LayerNorm 无仿射，使用总体方差。",
        "先求向量均值、总体方差，再求第 i 项归一化值，最后加回原输入分量。",
        "residual_component",
        "def residual_component(x, i, eps):\n    # TODO: LayerNorm 与残差\n    raise NotImplementedError\n",
        "def residual_component(x, i, eps):\n    mean = sum(x)/len(x)\n    var = sum((v-mean)**2 for v in x)/len(x)\n    return x[i]+(x[i]-mean)/(var+eps)**0.5\n",
        "def residual_component(x, i, eps):\n    mean = sum(x)/len(x)\n    var = sum((v-mean)**2 for v in x)/len(x)\n    return (x[i]-mean)/(var+eps)**0.5\n",
        [("正分量",([1,0,0,1],0,0.75),1.5),
         ("负分量",([1,0,0,1],1,0.75),-0.5),
         ("常量向量",([3,3,3],1,1e-5),3.0),
         ("非零均值",([2,4],1,3),4.5),
         ("单元素",([7],0,1e-5),7.0)]
    ),
    ("llm-studio",2):make(
        "BPE 单轮非重叠合并",
        "实现 merge_pair(ids, pair, new_id)。ids 为 token ID 列表，pair 为两个 ID 的元组，new_id 为新 ID。返回从左到右非重叠替换后的新列表；单轮不重新匹配新生成的 ID，也不修改输入。",
        "用下标扫描；匹配相邻两个 ID 时输出新 ID 并前进两位，否则复制一个 ID。",
        "merge_pair",
        "def merge_pair(ids, pair, new_id):\n    # TODO: 非重叠扫描\n    raise NotImplementedError\n",
        "def merge_pair(ids, pair, new_id):\n    out = []\n    i = 0\n    while i < len(ids):\n        if i+1 < len(ids) and (ids[i],ids[i+1]) == pair:\n            out.append(new_id)\n            i += 2\n        else:\n            out.append(ids[i])\n            i += 1\n    return out\n",
        "def merge_pair(ids, pair, new_id):\n    return [new_id if i+1 < len(ids) and (v,ids[i+1]) == pair else v for i,v in enumerate(ids)]\n",
        [("三个相同字节",([97,97,97],(97,97),256),[256,97]),
         ("两个独立匹配",([1,2,1,2],(1,2),256),[256,256]),
         ("不匹配",([1,3],(1,2),256),[1,3]),
         ("空输入",([],(1,2),256),[]),
         ("不递归合并",([1,2,2],(1,2),256),[256,2])]
    ),
    ("llm-studio",5):make(
        "二维 RoPE 相对位置点积",
        "实现 rope_dot(q, k, m, n, theta)。q 和 k 是二维有限向量，m/n 为位置，theta 为每步旋转弧度。返回 R(m*theta)q 与 R(n*theta)k 的点积。",
        "可直接旋转两向量，也可只将 k 旋转 (n-m)*theta 后与 q 点积。",
        "rope_dot",
        "def rope_dot(q, k, m, n, theta):\n    # TODO: 旋转与相对位置\n    raise NotImplementedError\n",
        "def rope_dot(q, k, m, n, theta):\n    import math\n    a = (n-m)*theta\n    c,s = math.cos(a),math.sin(a)\n    return q[0]*(k[0]*c-k[1]*s)+q[1]*(k[0]*s+k[1]*c)\n",
        "def rope_dot(q, k, m, n, theta):\n    import math\n    a = (m+n)*theta\n    c,s = math.cos(a),math.sin(a)\n    return q[0]*(k[0]*c-k[1]*s)+q[1]*(k[0]*s+k[1]*c)\n",
        [("零位差",((2,3),(4,5),0,0,1),23.0),
         ("四分之一圈",((1,0),(1,0),0,1,1.5707963267948966),0.0),
         ("共同平移",((1,0),(1,0),1,2,1.5707963267948966),0.0),
         ("正位差",((0,1),(1,0),0,1,1.5707963267948966),1.0),
         ("反向位差",((0,1),(1,0),1,0,1.5707963267948966),-1.0)]
    ),
    ("llm-studio",10):make(
        "KV Cache 账本与矩形掩码",
        "实现 kv_stats(layers, batch, total, heads, dim, bytes_per, chunk)。所有维度为正整数，1<=chunk<=total。返回 (K/V payload 字节数, 单个注意力矩阵可见元素数)，不计 allocator 或临时张量。",
        "K 和 V 各一份。当前 query 的绝对位置从 total-chunk 开始，每行可见元素数为绝对位置加一。",
        "kv_stats",
        "def kv_stats(layers, batch, total, heads, dim, bytes_per, chunk):\n    # TODO: KV 容量与 offset\n    raise NotImplementedError\n",
        "def kv_stats(layers, batch, total, heads, dim, bytes_per, chunk):\n    payload = 2*layers*batch*total*heads*dim*bytes_per\n    return payload, sum(total-chunk+i+1 for i in range(chunk))\n",
        "def kv_stats(layers, batch, total, heads, dim, bytes_per, chunk):\n    return 2*layers*batch*total*heads*dim*bytes_per, chunk*(chunk+1)//2\n",
        [("原课程 chunk", (2,2,7,4,8,4,3),(7168,18)),
         ("单 token decode",(2,2,7,4,8,4,1),(7168,7)),
         ("完整 prefill",(2,2,7,4,8,4,7),(7168,28)),
         ("更少 KV heads 与字节",(2,2,7,2,8,2,3),(1792,18)),
         ("最小矩阵",(1,1,1,1,1,2,1),(4,1))]
    ),
    ("post-training",3):make(
        "Rank-1 LoRA 前向",
        "实现 lora_forward(w, a, b, x, alpha)。w 为 dout×din 整数矩阵，a 为长度 din 的 rank-1 行向量，b 为长度 dout 的列向量，x 长度 din，alpha 为整数。返回列表 W*x+alpha*b*(a*x)。不训练参数、不修改输入。",
        "先计算标量 a*x，再按输出维度分别计算基础路径与低秩增量；rank=1 所以缩放为 alpha。",
        "lora_forward",
        "def lora_forward(w, a, b, x, alpha):\n    # TODO: 基础前向与低秩增量\n    raise NotImplementedError\n",
        "def lora_forward(w, a, b, x, alpha):\n    ax = sum(v*t for v,t in zip(a,x))\n    return [sum(v*t for v,t in zip(row,x))+alpha*bi*ax for row,bi in zip(w,b)]\n",
        "def lora_forward(w, a, b, x, alpha):\n    ax = sum(v*t for v,t in zip(a,x))\n    return [alpha*bi*ax for bi in b]\n",
        [("基础与增量",([[1,0],[0,1]],[1,2],[2,3],[1,2],2),[21,32]),
         ("B 零初始化",([[1,0],[0,1]],[1,2],[0,0],[1,2],2),[1,2]),
         ("零缩放",([[2,3]],[1,2],[4],[1,2],0),[8]),
         ("负增量",([[1]],[2],[-3],[4],1),[-20]),
         ("非方阵",([[1,2,3],[0,1,0]],[1,0,1],[1,2],[1,2,3],1),[18,10])]
    ),
})

EXERCISES.update({
    ("post-training",1):make(
        "SFT 下一 Token 监督标签",
        "实现 labels(ids, supervised)。ids 与布尔监督标记等长，标记对应原始 token 位置；PAD=93 永远忽略。返回 ids[1:] 对应的标签列表，非监督或 PAD 位置用 -100。空序列和单 token 返回空列表。",
        "目标与监督标记都从索引 1 开始；不能使用输入 token 位置的掩码。",
        "labels",
        "def labels(ids, supervised):\n    # TODO: 对齐下一 token 与监督掩码\n    raise NotImplementedError\n",
        "def labels(ids, supervised):\n    return [t if ok and t!=93 else -100 for t,ok in zip(ids[1:],supervised[1:])]\n",
        "def labels(ids, supervised):\n    return [t if ok and t!=93 else -100 for t,ok in zip(ids[1:],supervised[:-1])]\n",
        [("助手正文与 EOS",([90,1,91,3,92,93],[False,False,False,True,True,True]),[-100,-100,3,92,-100]),
         ("首位不作目标",([8,9],[True,False]),[-100]),
         ("全监督但忽略 PAD",([1,2,93],[True,True,True]),[2,-100]),
         ("无监督",([1,2,3],[False,False,False]),[-100,-100]),
         ("单 token",([92],[True]),[])]
    ),
    ("post-training",4):make(
        "均匀 INT4 编码与打包",
        "实现 pack_int4(weights, scale)。weights 为有限数值列表，scale 为正数。按 Python round 最近偶数舍入，裁剪至 [-7,7]，code=q+7；高 nibble 在前，奇数长度低 nibble 补 7。返回字节整数列表。仅为均匀 INT4，不是 NF4。",
        "先量化得到 0..14 的 code，再每两个 code 合成一个 byte，高位乘16。",
        "pack_int4",
        "def pack_int4(weights, scale):\n    # TODO: 舍入、裁剪、编码、打包\n    raise NotImplementedError\n",
        "def pack_int4(weights, scale):\n    codes = [max(-7,min(7,round(w/scale)))+7 for w in weights]\n    if len(codes)%2:\n        codes.append(7)\n    return [16*codes[i]+codes[i+1] for i in range(0,len(codes),2)]\n",
        "def pack_int4(weights, scale):\n    return [max(-7,min(7,round(w/scale)))+7 for w in weights]\n",
        [("零值",([0,0],1),[119]),("两端",([-7,7],1),[14]),
         ("奇数补位",([1,-1,2],1),[134,151]),
         ("最近偶数舍入",([0.5,1.5,-0.5,-1.5],1),[121,117]),
         ("裁剪与 scale",([-10,10],0.5),[14])]
    ),
    ("post-training",5):make(
        "Bradley–Terry 成对偏好概率",
        "实现 preference(chosen, rejected, wq, wl, bias)。chosen/rejected 为 (正确性,长度) 数值对，权重和 bias 为有限数值；返回线性奖励下 chosen 优于 rejected 的 sigmoid 概率。输入仅为合成特征，要求大正负差值也能稳定计算。",
        "共同 bias 抵消；用差值而不是单个绝对奖励。负差值可用 exp(delta)/(1+exp(delta))。",
        "preference",
        "def preference(chosen, rejected, wq, wl, bias):\n    # TODO: 成对差值与稳定 sigmoid\n    raise NotImplementedError\n",
        "def preference(chosen, rejected, wq, wl, bias):\n    import math\n    d = wq*(chosen[0]-rejected[0])+wl*(chosen[1]-rejected[1])\n    if d>=0:\n        return 1/(1+math.exp(-d))\n    e=math.exp(d)\n    return e/(1+e)\n",
        "def preference(chosen, rejected, wq, wl, bias):\n    import math\n    return 1/(1+math.exp(-(wq*chosen[0]+wl*chosen[1]+bias)))\n",
        [("平局",((1,2),(1,2),2,1,0),0.5),
         ("共同 bias 不影响",((1,0),(0,0),2,0,100),0.8807970779778823),
         ("长度捷径反转",((1,0),(0,6),2,1,0),0.01798620996209156),
         ("大正差",((1,0),(0,0),1000,0,0),1.0),
         ("大负差",((0,0),(1,0),1000,0,0),0.0)]
    ),
    ("post-training",6):make(
        "DPO 相对参考策略损失",
        "实现 dpo_loss(pc, pr, rc, rr, beta)。pc/pr 为当前策略 chosen/rejected 响应的 log-prob 和，rc/rr 为参考策略对应值；beta>=0。返回稳定的 -log(sigmoid(beta*((pc-pr)-(rc-rr))))。不执行模型训练。",
        "计算 policy 与 reference 的偏好差之差。softplus(x) 可用 max(x,0)+log1p(exp(-abs(x)))。",
        "dpo_loss",
        "def dpo_loss(pc, pr, rc, rr, beta):\n    # TODO: 相对 margin 与稳定 softplus\n    raise NotImplementedError\n",
        "def dpo_loss(pc, pr, rc, rr, beta):\n    import math\n    x=-beta*((pc-pr)-(rc-rr))\n    return max(x,0)+math.log1p(math.exp(-abs(x)))\n",
        "def dpo_loss(pc, pr, rc, rr, beta):\n    import math\n    x=-beta*(pc-pr)\n    return max(x,0)+math.log1p(math.exp(-abs(x)))\n",
        [("policy 等于 reference",(-2,-1,-2,-1,0.4),0.6931471805599453),
         ("相对偏好增强",(-1,-5,-3,-3,0.4),0.1839007408883388),
         ("beta 为零",(-2,-1,-4,-3,0),0.6931471805599453),
         ("大负 margin",(-1001,-1,-1,-1,1),1000.0),
         ("大正 margin",(-1,-1001,-1,-1,1),0.0)]
    ),
    ("post-training",8):make(
        "PPO 有符号裁剪代理目标",
        "实现 ppo_objective(ratio, advantage, eps)。ratio 为正概率比，advantage 可正可负，0<=eps<1。返回最大化目标 min(ratio*A, clip(ratio,1-eps,1+eps)*A)，不是负号后的 actor loss。",
        "先裁剪 ratio，再分别乘以 advantage，比较两个有符号结果，不能先取较小 ratio 再乘负优势。",
        "ppo_objective",
        "def ppo_objective(ratio, advantage, eps):\n    # TODO: 有符号双分支最小值\n    raise NotImplementedError\n",
        "def ppo_objective(ratio, advantage, eps):\n    clipped=max(1-eps,min(1+eps,ratio))\n    return min(ratio*advantage,clipped*advantage)\n",
        "def ppo_objective(ratio, advantage, eps):\n    return max(1-eps,min(1+eps,ratio))*advantage\n",
        [("正优势高比率",(1.5,2,0.2),2.4),
         ("负优势低比率",(0.5,-2,0.2),-1.6),
         ("负优势高比率",(1.5,-2,0.2),-3.0),
         ("正优势低比率",(0.5,2,0.2),1.0),
         ("零优势",(1.5,0,0.2),0.0)]
    ),
    ("post-training",9):make(
        "GRPO 组内标准化优势",
        "实现 group_advantage(rewards, index, eps)。rewards 是同一 prompt 的非空有限奖励列表，index 为合法下标，eps>0。返回指定响应的 (r-mean)/(总体标准差+eps)。不混合不同 prompt，不执行策略更新。",
        "总体方差除以 G，而非 G-1；全组奖励相同时分子为零。",
        "group_advantage",
        "def group_advantage(rewards, index, eps):\n    # TODO: 总体方差与组内优势\n    raise NotImplementedError\n",
        "def group_advantage(rewards, index, eps):\n    mu=sum(rewards)/len(rewards)\n    std=(sum((v-mu)**2 for v in rewards)/len(rewards))**0.5\n    return (rewards[index]-mu)/(std+eps)\n",
        "def group_advantage(rewards, index, eps):\n    mu=sum(rewards)/len(rewards)\n    return rewards[index]-mu\n",
        [("正优势",([1,0,1,0],0,0.5),0.5),
         ("负优势",([1,0,1,0],1,0.1),-5/6),
         ("全相同",([0.5,0.5],1,1e-8),0.0),
         ("单响应",([3],0,1e-8),0.0),
         ("不同尺度",([2,6],1,0.5),0.8)]
    ),
})

EXERCISES.update({
    ("ai-infra",8):make(
        "TP 行切分归约与偏置",
        "实现 row_parallel(partials, bias)。partials 是至少一个 rank 的等长输出部分和向量，bias 为同长度向量。逐元素归约全部部分和并只加一次 bias，返回新列表。",
        "对每个输出位置求跨 rank 的和，最后加偏置。不能让每个分片都加完整 bias。",
        "row_parallel",
        "def row_parallel(partials, bias):\n    # TODO: 归约部分和并加入偏置\n    raise NotImplementedError\n",
        "def row_parallel(partials, bias):\n    return [sum(row[i] for row in partials)+b for i,b in enumerate(bias)]\n",
        "def row_parallel(partials, bias):\n    return [sum(row[i]+b for row in partials) for i,b in enumerate(bias)]\n",
        [("原课首分量",([[5],[25]],[1]),[31]),
         ("两列输出",([[2,3],[4,5]],[1,-1]),[7,7]),
         ("单 rank",([[1,2]],[3,4]),[4,6]),
         ("三个 rank",([[1,2],[3,4],[-1,-2]],[2,0]),[5,4]),
         ("零偏置",([[1,-1],[-1,2]],[0,0]),[0,1])]
    ),
    ("ai-infra",9):make(
        "PP 理想前向气泡率",
        "实现 pipeline_bubble(stages, microbatches)。两个参数均为正整数，每个 stage 每个 microbatch 使用一个时隙，通信开销为零，仅考虑前向。返回空闲 stage-slot 占全部 stage-slot 的比例。",
        "总时长 P+M-1，总容量 P*T，有效工作 P*M。",
        "pipeline_bubble",
        "def pipeline_bubble(stages, microbatches):\n    # TODO: 计算流水线气泡率\n    raise NotImplementedError\n",
        "def pipeline_bubble(stages, microbatches):\n    return (stages-1)/(stages+microbatches-1)\n",
        "def pipeline_bubble(stages, microbatches):\n    return (stages-1)/microbatches\n",
        [("原课程", (4,8),3/11),("更多 microbatch",(4,32),3/35),
         ("单 stage",(1,8),0.0),("单 microbatch",(4,1),0.75),
         ("双 stage",(2,2),1/3)]
    ),
    ("ai-infra",10):make(
        "ZeRO 理想持久状态账本",
        "实现 zero_bytes(params, ranks, stage)。params 为非负整数，ranks 为正整数，stage 为 0..3。BF16 权重与梯度各2 B/参数，优化器及 master 共12 B/参数；按 ZeRO 阶段理想均分，返回每 rank 持久字节数，不计激活和临时 gather。",
        "阶段1只分片12 B状态，阶段2再分片梯度，阶段3再分片权重。使用普通除法表达理想均分。",
        "zero_bytes",
        "def zero_bytes(params, ranks, stage):\n    # TODO: 分项理想持久预算\n    raise NotImplementedError\n",
        "def zero_bytes(params, ranks, stage):\n    replicated=(16,4,2,0)[stage]\n    return params*(replicated+(16-replicated)/ranks)\n",
        "def zero_bytes(params, ranks, stage):\n    return 16*params/ranks if stage else 16*params\n",
        [("ZeRO-0",(8000000000,8,0),128000000000.0),
         ("ZeRO-1",(8000000000,8,1),44000000000.0),
         ("ZeRO-2",(8000000000,8,2),30000000000.0),
         ("ZeRO-3",(8000000000,8,3),16000000000.0),
         ("单 rank 无收益",(100,1,3),1600.0)]
    ),
    ("ai-infra",11):make(
        "Ring AllReduce 每 rank 发送量",
        "实现 ring_send_bytes(ranks, payload)。ranks 为正整数，payload 为非负整数且可整除 ranks；单向逻辑环采用等长 chunk。返回 ReduceScatter 与 AllGather 合计每 rank 发送的字节数（不含接收）。",
        "每阶段 ranks-1 轮，每轮发送 payload/ranks 字节；两阶段相加。",
        "ring_send_bytes",
        "def ring_send_bytes(ranks, payload):\n    # TODO: 两阶段通信量\n    raise NotImplementedError\n",
        "def ring_send_bytes(ranks, payload):\n    return 2*(ranks-1)*(payload//ranks)\n",
        "def ring_send_bytes(ranks, payload):\n    return (ranks-1)*(payload//ranks)\n",
        [("原课字节数",(8,1024),1792),("双 rank",(2,128),128),
         ("单 rank",(1,512),0),("零 payload",(4,0),0),
         ("三 rank",(3,90),120)]
    ),
    ("ai-infra",14):make(
        "兼容命名空间内最长 Token 前缀",
        "实现 prefix_hit(query, namespace, entries)。query 是 token ID 列表，namespace 为 (tenant,model,adapter) 三元组；entries 为 (命名空间, token 列表) 的列表。只比较相同命名空间，返回从首 token 开始的最长共同前缀长度；空或不匹配返回0。",
        "逐条检查兼容身份，按序比较 token，首次不同立即停止，再取各候选长度最大值。",
        "prefix_hit",
        "def prefix_hit(query, namespace, entries):\n    # TODO: 匹配命名空间与最长公共前缀\n    raise NotImplementedError\n",
        "def prefix_hit(query, namespace, entries):\n    best=0\n    for ns,tokens in entries:\n        if ns!=namespace:\n            continue\n        count=0\n        for a,b in zip(query,tokens):\n            if a!=b:\n                break\n            count+=1\n        best=max(best,count)\n    return best\n",
        "def prefix_hit(query, namespace, entries):\n    return max((sum(a==b for a,b in zip(query,tokens)) for ns,tokens in entries),default=0)\n",
        [("最长分支",([1,2,8,9],("a","m","x"),[(("a","m","x"),[1,2,3,4]),(("a","m","x"),[1,2,8])]),3),
         ("后缀不能命中",([9,2,3,4],("a","m","x"),[(("a","m","x"),[1,2,3,4])]),0),
         ("不兼容身份",([1,2],("a","m","x"),[(("b","m","x"),[1,2]),(("a","m","y"),[1,2])]),0),
         ("查询较短",([1],("a","m","x"),[(("a","m","x"),[1,2])]),1),
         ("空缓存",([1],("a","m","x"),[]),0)]
    ),
    ("ai-infra",18):make(
        "推理 FIFO 队首接纳",
        "实现 admit_head(queue, free_blocks, free_slots)。queue 为 FIFO 请求列表，每项 (id,prompt,generation,hit)，token 数均为非负整数且 hit<=prompt；块长4。只检查队首；若有空闲槽位且私有块预算足够，返回 (id,需要私有块数)，否则返回 None。输入空闲块已扣除常驻共享块，不修改队列。",
        "只检查 queue[0]，私有 token 数为 prompt+generation-hit，向上取整。队首阻塞时不能绕行。",
        "admit_head",
        "def admit_head(queue, free_blocks, free_slots):\n    # TODO: FIFO 与容量门禁\n    raise NotImplementedError\n",
        "def admit_head(queue, free_blocks, free_slots):\n    if not queue or free_slots<=0:\n        return None\n    rid,prompt,generation,hit=queue[0]\n    need=(prompt+generation-hit+3)//4\n    return (rid,need) if need<=free_blocks else None\n",
        "def admit_head(queue, free_blocks, free_slots):\n    if free_slots<=0:\n        return None\n    for rid,prompt,generation,hit in queue:\n        need=(prompt+generation-hit+3)//4\n        if need<=free_blocks:\n            return rid,need\n    return None\n",
        [("共享前缀",([("A",8,4,4)],4,2),("A",2)),
         ("队首阻塞不绕行",([("C",8,2,0),("D",4,1,4)],1,2),None),
         ("无活跃槽位",([("A",8,4,4)],4,0),None),
         ("不足一块向上取整",([("D",4,1,4)],1,1),("D",1)),
         ("空队列",([],4,2),None)]
    ),
})

def get_exercise(course,number):
    return EXERCISES.get((course,number))

def practice_controls(exercise, practice_only=False):
    if exercise is None:
        return ""
    h=escape
    options = '<option value="practice" selected>编程填空与自测</option>' if practice_only else '<option value="example">完整实验</option><option value="practice">编程填空与自测</option>'
    hidden = "" if practice_only else " hidden"
    draft_note = "" if practice_only else "切换模式保留本次页面的两个编辑草稿。"
    return f'''<section class="practice-choice">
<label>学习模式<select data-python-mode aria-label="Python 学习模式">{options}</select></label>
<div data-python-practice{hidden}><h3>{h(exercise["title"])}</h3><p>{h(exercise["task"])}</p>
<details><summary>查看提示</summary><p>{h(exercise["hint"])}</p></details>
<p class="muted">运行公开测试，反馈每组输入的通过或失败。只供学习自测，不是防作弊考试或服务端认证。{draft_note}</p></div>
<textarea hidden data-python-starter>{h(exercise["starter"])}</textarea>
<textarea hidden data-python-checks>{h(exercise["checks"])}</textarea>
</section>'''
