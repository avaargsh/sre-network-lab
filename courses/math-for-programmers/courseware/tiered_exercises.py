"""Additional independent levels; L1 registry remains unchanged."""
from exercises import make

TIERED_EXERCISES = {
    ("llm-studio",2,2): make(
        "BPE 多轮有序合并",
        "实现 encode(ids, rules)。ids 是 token ID 列表，rules 是按训练顺序排列的 (a,b,new_id) 列表；每轮从左到右非重叠合并，随后使用下一条规则。返回新列表，不修改输入，不重新统计词频。",
        "逐条规则扫描上轮结果；匹配后前进两位，否则前进一位。后一轮可以使用前一轮的新 ID。",
        "encode",
        "def encode(ids, rules):\n    # TODO: 依次应用已学习规则\n    raise NotImplementedError\n",
        "def encode(ids, rules):\n    result=list(ids)\n    for a,b,new in rules:\n        out=[]\n        i=0\n        while i<len(result):\n            if i+1<len(result) and (result[i],result[i+1])==(a,b):\n                out.append(new)\n                i+=2\n            else:\n                out.append(result[i])\n                i+=1\n        result=out\n    return result\n",
        "def encode(ids, rules):\n    result=list(ids)\n    for a,b,new in reversed(rules):\n        out=[]\n        i=0\n        while i<len(result):\n            if i+1<len(result) and (result[i],result[i+1])==(a,b):\n                out.append(new)\n                i+=2\n            else:\n                out.append(result[i])\n                i+=1\n        result=out\n    return result\n",
        [("级联合并",([97,98,99],[(97,98,256),(256,99,257)]),[257]),
         ("非重叠",([97,97,97],[(97,97,256)]),[256,97]),
         ("空规则",([1,2],[]),[1,2]),
         ("空输入",([],[(1,2,256)]),[]),
         ("顺序敏感",([1,2,3],[(1,2,256),(2,3,257)]),[256,3])]
    ),
    ("llm-studio",2,3): make(
        "BPE 字节级解码与未知字符",
        "实现 decode(ids, rules)。初始 ID 0..255 表示字节；规则 (a,b,new_id) 按拓扑顺序给出，new_id>=256 且唯一，a/b 必须是已定义 ID；ids 中所有 ID 已定义且展开后构成有效 UTF-8。返回原始字符串。不能逐 token 单独 UTF-8 解码。",
        "建立 ID 到 bytes 的词表；依次拼接父节点的字节串；把全部 token 展开并连接后统一 UTF-8 解码。",
        "decode",
        "def decode(ids, rules):\n    # TODO: 构建字节词表并统一解码\n    raise NotImplementedError\n",
        "def decode(ids, rules):\n    vocab={i:bytes([i]) for i in range(256)}\n    for a,b,new in rules:\n        vocab[new]=vocab[a]+vocab[b]\n    return b''.join(vocab[i] for i in ids).decode('utf-8')\n",
        "def decode(ids, rules):\n    vocab={i:bytes([i]) for i in range(256)}\n    for a,b,new in rules:\n        vocab[new]=vocab[a]+vocab[b]\n    return ''.join(vocab[i].decode('utf-8') for i in ids)\n",
        [("ASCII 级联",([257],[(97,98,256),(256,99,257)]),"abc"),
         ("汉字分片",([256,173],[(228,184,256)]),"中"),
         ("未知 emoji",([240,159,167,160],[]),"🧠"),
         ("混合字符",([65,228,184,173,66],[]),"A中B"),
         ("空文本",([],[]),"")]
    ),
}

TIERED_EXERCISES.update({
    ("deep-learning",13,2):make(
        "带因果掩码的注意力概率",
        "实现 weight(scores, pos, key)。scores 为单行有限缩放分数，pos 和 key 为合法零基下标。只在 key<=pos 时参与稳定 Softmax，返回指定 key 概率，未来位置返回0。",
        "先判断可见性，再减可见最大值并计算归一化分母。",
        "weight",
        "def weight(scores, pos, key):\n    raise NotImplementedError\n",
        "def weight(scores, pos, key):\n    import math\n    if key>pos:\n        return 0.0\n    visible=scores[:pos+1]\n    m=max(visible)\n    return math.exp(scores[key]-m)/sum(math.exp(s-m) for s in visible)\n",
        "def weight(scores, pos, key):\n    import math\n    m=max(scores)\n    return math.exp(scores[key]-m)/sum(math.exp(s-m) for s in scores)\n",
        [("未来屏蔽",([0,0],0,1),0.0),("首位置",([0,1000],0,0),1.0),
         ("等权",([1000,1000],1,0),0.5),("非均匀",([0,0.6931471805599453],1,1),2/3),
         ("可见三项",([0,0,0,100],2,2),1/3)]
    ),
    ("deep-learning",13,3):make(
        "从 Q/K/V 到因果注意力输出",
        "实现 attention_component(q, keys, values, pos, col)。q 与每个 key 是等长非空向量；values 为同数量等长向量。pos 为当前 query 的绝对位置，col 为合法输出列。计算缩放点积、因果掩码、稳定 Softmax 和指定 value 列的加权输出。",
        "分数为 dot(q,k)/sqrt(len(q))；仅遍历前 pos+1 个 key 和 value。",
        "attention_component",
        "def attention_component(q, keys, values, pos, col):\n    raise NotImplementedError\n",
        "def attention_component(q, keys, values, pos, col):\n    import math\n    s=[sum(a*b for a,b in zip(q,k))/math.sqrt(len(q)) for k in keys[:pos+1]]\n    m=max(s)\n    w=[math.exp(x-m) for x in s]\n    return sum(a*v[col] for a,v in zip(w,values))/sum(w)\n",
        "def attention_component(q, keys, values, pos, col):\n    import math\n    s=[sum(a*b for a,b in zip(q,k)) for k in keys[:pos+1]]\n    m=max(s)\n    w=[math.exp(x-m) for x in s]\n    return sum(a*v[col] for a,v in zip(w,values))/sum(w)\n",
        [("首 token",([1],[[1],[2]],[[3,4],[8,9]],0,1),4.0),
         ("等权",([0,0],[[1,0],[0,1]],[[2],[8]],1,0),5.0),
         ("四维缩放",([2,0,0,0],[[0,0,0,0],[0.6931471805599453,0,0,0]],[[0],[9]],1,0),6.0),
         ("未来 value",([0],[[0],[0],[0]],[[2],[6],[100]],1,0),4.0),
         ("稳定分数",([1],[[1000],[1000]],[[4],[8]],1,0),6.0)]
    ),
    ("deep-learning",14,2):make(
        "位置独立 FFN 与残差",
        "实现 ffn_residual(x,w1,w2)。x 为输入向量；w1、w2 每行表示一个输出单元，无 bias，维度合法。返回 x+W2*ReLU(W1*x) 的整数列表。",
        "先做第一层矩阵向量乘、逐元素 ReLU，再做第二层乘法，最后加回 x。",
        "ffn_residual",
        "def ffn_residual(x,w1,w2):\n    raise NotImplementedError\n",
        "def ffn_residual(x,w1,w2):\n    h=[max(0,sum(a*b for a,b in zip(row,x))) for row in w1]\n    return [v+sum(a*b for a,b in zip(row,h)) for v,row in zip(x,w2)]\n",
        "def ffn_residual(x,w1,w2):\n    h=[sum(a*b for a,b in zip(row,x)) for row in w1]\n    return [v+sum(a*b for a,b in zip(row,h)) for v,row in zip(x,w2)]\n",
        [("ReLU",([-2],[[1]],[[3]]),[-2]),("正增量",([2],[[1]],[[3]]),[8]),
         ("非方阵",([1,2],[[1,1],[-1,0],[0,1]],[[1,0,1],[0,2,1]]),[6,4]),
         ("零投影",([1,-1],[[1,2]],[[0],[0]]),[1,-1]),
         ("混合符号",([2,-1],[[1,0],[0,1]],[[0,1],[1,0]]),[2,1])]
    ),
    ("deep-learning",14,3):make(
        "首 token 简化 Pre-Norm 双残差",
        "实现 block_component(x,col,eps,scale)。首 token 的注意力投影为单位矩阵，先计算 U=x+LN(x)，再计算 Y=U+scale*ReLU(LN(U))。LN 无仿射、总体方差，eps>0。返回 Y 的指定分量。此为固定 FFN 教学特例。",
        "两次归一化分别基于 x 与 U，第二次不能复用第一次的均值方差。",
        "block_component",
        "def block_component(x,col,eps,scale):\n    raise NotImplementedError\n",
        "def block_component(x,col,eps,scale):\n    def norm(v):\n        m=sum(v)/len(v)\n        d=(sum((a-m)**2 for a in v)/len(v)+eps)**0.5\n        return [(a-m)/d for a in v]\n    u=[a+b for a,b in zip(x,norm(x))]\n    return u[col]+scale*max(0,norm(u)[col])\n",
        "def block_component(x,col,eps,scale):\n    m=sum(x)/len(x)\n    d=(sum((a-m)**2 for a in x)/len(x)+eps)**0.5\n    z=(x[col]-m)/d\n    return x[col]+z+scale*max(0,z)\n",
        [("禁用 FFN",([1,-1],0,3,0),1.5),
         ("正分量双归一化",([1,-1],0,3,2),1.5+3/(5.25**0.5)),
         ("负分量",([1,-1],1,3,2),-1.5),
         ("常量向量",([3,3],0,1,2),3.0),
         ("非零均值",([2,4],1,3,1),4.5+1.5/(5.25**0.5))]
    ),
    ("llm-studio",5,2):make(
        "多频率 RoPE 分量旋转",
        "实现 rotated(x,pos,base,index)。x 为偶数维非空向量，相邻两项配对，base>0，index 为合法下标。第 i 对起始下标 i=0,2,...，角度 pos/base**(i/len(x))。返回旋转后的指定分量。",
        "先求 index 所属的偶数下标；区分偶数项 a*cos-b*sin 与奇数项 a*sin+b*cos。",
        "rotated",
        "def rotated(x,pos,base,index):\n    raise NotImplementedError\n",
        "def rotated(x,pos,base,index):\n    import math\n    i=index-index%2\n    a=pos/base**(i/len(x))\n    c,s=math.cos(a),math.sin(a)\n    return x[i]*c-x[i+1]*s if index%2==0 else x[i]*s+x[i+1]*c\n",
        "def rotated(x,pos,base,index):\n    import math\n    i=index-index%2\n    c,s=math.cos(pos),math.sin(pos)\n    return x[i]*c-x[i+1]*s if index%2==0 else x[i]*s+x[i+1]*c\n",
        [("零位置",([2,3,4,5],0,4,3),5.0),("首对",([1,0],1.5707963267948966,4,1),1.0),
         ("第二对频率",([0,0,1,0],3.141592653589793,4,3),1.0),
         ("负旋转",([1,0],-1.5707963267948966,4,1),-1.0),
         ("偶数分量",([0,1],1.5707963267948966,4,0),-1.0)]
    ),
    ("llm-studio",5,3):make(
        "多维 RoPE 相对位置注意力分数",
        "实现 relative_score(q,k,m,n,base)。q/k 同偶数维，base>0，相邻分量配对。按每对频率旋转 Q/K 后求点积并除以 sqrt(d)，返回缩放分数。",
        "利用相对位差 n-m，仅旋转每对 k；累计点积后缩放。",
        "relative_score",
        "def relative_score(q,k,m,n,base):\n    raise NotImplementedError\n",
        "def relative_score(q,k,m,n,base):\n    import math\n    d=len(q)\n    total=0.0\n    for i in range(0,d,2):\n        a=(n-m)/base**(i/d)\n        c,s=math.cos(a),math.sin(a)\n        total+=q[i]*(k[i]*c-k[i+1]*s)+q[i+1]*(k[i]*s+k[i+1]*c)\n    return total/math.sqrt(d)\n",
        "def relative_score(q,k,m,n,base):\n    import math\n    return sum(a*b for a,b in zip(q,k))/math.sqrt(len(q))\n",
        [("相同位置",([1,2,3,4],[1,0,1,0],5,5,4),2.0),
         ("相对旋转",([0,1],[1,0],0,1.5707963267948966,4),2**-0.5),
         ("共同平移",([0,1],[1,0],10,10+1.5707963267948966,4),2**-0.5),
         ("多频率",([0,0,0,1],[0,0,1,0],0,3.141592653589793,4),0.5),
         ("反向位差",([0,1],[1,0],1.5707963267948966,0,4),-2**-0.5)]
    ),
    ("llm-studio",10,2):make(
        "Chunk Decode 矩形因果掩码",
        "实现 mask(total,chunk)。1<=chunk<=total。返回 chunk 行、total 列的0/1整数矩阵，行 i 的绝对 query 位置为 total-chunk+i。",
        "可见条件 key 下标<=绝对 query 位置，不能直接使用局部行号。",
        "mask",
        "def mask(total,chunk):\n    raise NotImplementedError\n",
        "def mask(total,chunk):\n    return [[int(j<=total-chunk+i) for j in range(total)] for i in range(chunk)]\n",
        "def mask(total,chunk):\n    return [[int(j<=i) for j in range(total)] for i in range(chunk)]\n",
        [("单 token",(4,1),[[1,1,1,1]]),("完整 prefill",(2,2),[[1,0],[1,1]]),
         ("两行 chunk",(4,2),[[1,1,1,0],[1,1,1,1]]),("最小",(1,1),[[1]]),
         ("三行 chunk",(4,3),[[1,1,0,0],[1,1,1,0],[1,1,1,1]])]
    ),
    ("llm-studio",10,3):make(
        "多请求 KV 容量预算",
        "实现 fit_kv(lengths,reserve,layers,heads,dim,bpe,budget)。lengths/reserve 为等长非负整数列表，分别是历史与生成预留 token；其余维度为正整数，budget 为非负字节数。返回 (总 KV 字节, 是否不超过预算)。K/V 各一份，所有请求独立，不计分页或碎片。",
        "所有请求的历史和预留 token 相加，再乘每 token 的双份 K/V 字节数。",
        "fit_kv",
        "def fit_kv(lengths,reserve,layers,heads,dim,bpe,budget):\n    raise NotImplementedError\n",
        "def fit_kv(lengths,reserve,layers,heads,dim,bpe,budget):\n    need=2*layers*heads*dim*bpe*(sum(lengths)+sum(reserve))\n    return need,need<=budget\n",
        "def fit_kv(lengths,reserve,layers,heads,dim,bpe,budget):\n    need=2*layers*heads*dim*bpe*sum(lengths)\n    return need,need<=budget\n",
        [("恰好预算",([2,3],[1,2],2,2,4,2,512),(512,True)),
         ("差一字节",([2,3],[1,2],2,2,4,2,511),(512,False)),
         ("GQA 教学账本",([4],[0],1,2,8,2,128),(256,False)),
         ("空请求",([],[],2,2,4,2,0),(0,True)),
         ("预留不能漏算",([0],[1],1,1,1,2,0),(4,False))]
    ),
    ("llm-studio",12,2):make(
        "请求级 SLO 与吞吐账本",
        "实现 slo_summary(rows,limit)。rows 含 (arrival,first,end,tokens)，时间有效、tokens 为正整数；limit 为非负 TTFT 上限。返回 (达标请求数,总生成token数,从最早到达到最晚完成的时长)。空列表返回三个0。",
        "TTFT 从各自 arrival 计算，达标包含等于上限；时间范围取 max(end)-min(arrival)。",
        "slo_summary",
        "def slo_summary(rows,limit):\n    raise NotImplementedError\n",
        "def slo_summary(rows,limit):\n    if not rows:\n        return 0,0,0\n    return sum(f-a<=limit for a,f,e,t in rows),sum(t for a,f,e,t in rows),max(e for a,f,e,t in rows)-min(a for a,f,e,t in rows)\n",
        "def slo_summary(rows,limit):\n    if not rows:\n        return 0,0,0\n    return sum(f<=limit for a,f,e,t in rows),sum(t for a,f,e,t in rows),max(e for a,f,e,t in rows)\n",
        [("非零到达",([(5,7,8,2)],2),(1,2,3)),
         ("混合达标",([(0,5,9,5),(1,4,5,2)],3),(1,7,9)),
         ("空请求",([],1),(0,0,0)),("等于上限",([(3,3,3,1)],0),(1,1,0)),
         ("乱序记录",([(4,5,6,2),(2,3,7,5)],1),(2,7,5))]
    ),
    ("llm-studio",12,3):make(
        "连续批处理离散调度",
        "实现 finish_ticks(requests,slots)。requests 按到达时刻非降序排列，每项 (arrival,prompt,output)，arrival 为非负整数、prompt>=0、output>=1，slots>=1。每 tick 开始按 FIFO 将已到达请求填入空槽，每活跃请求每 tick 消耗一个 prefill 或 decode 单位；完成于该 tick 结束，下一 tick 才释放槽位供新请求使用。返回所有请求完成的绝对时刻，空列表返回0。",
        "把每个请求的剩余工作量建模为 prompt+output；每轮先填槽、再扣减、删除已完成请求、时钟加1。空闲可跳到下一到达时刻。",
        "finish_ticks",
        "def finish_ticks(requests,slots):\n    raise NotImplementedError\n",
        "def finish_ticks(requests,slots):\n    t=i=0\n    active=[]\n    while i<len(requests) or active:\n        if not active and i<len(requests):\n            t=max(t,requests[i][0])\n        while i<len(requests) and requests[i][0]<=t and len(active)<slots:\n            a,p,o=requests[i]\n            active.append(p+o)\n            i+=1\n        active=[v-1 for v in active if v>1]\n        t+=1\n    return t\n",
        "def finish_ticks(requests,slots):\n    return sum(p+o for a,p,o in requests)\n",
        [("原课程",([(0,4,5),(0,1,1),(1,1,2),(2,1,1)],2),9),
         ("单槽",([(0,1,2),(0,0,1)],1),4),
         ("到达间隔",([(2,0,1),(7,1,1)],2),9),
         ("空请求",([],2),0),("连续填槽",([(0,0,4),(0,0,1),(0,0,2)],2),4)]
    ),
})

TIERED_EXERCISES.update({
    ("post-training",1,2):make(
        "多轮 SFT 助手监督标签",
        "实现 sft_labels(turns)。turns 是 (role,tokens) 列表，role 为 user 或 assistant；角色标记90/91，轮末 EOS=92。只监督 assistant 正文及其 EOS，按下一 token 位移；返回标签列表，忽略用 -100。",
        "先构造 token 和逐位置标记，再统一位移。",
        "sft_labels",
        "def sft_labels(turns):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def sft_labels(turns):\n    ids=[]; flags=[]\n    for role,tokens in turns:\n        ids.extend([90 if role==\"user\" else 91]+tokens+[92])\n        flags.extend([False]+[role==\"assistant\"]*(len(tokens)+1))\n    return [t if ok else -100 for t,ok in zip(ids[1:],flags[1:])]\n",
        "def sft_labels(turns):\n    ids=[]; flags=[]\n    for role,tokens in turns:\n        ids.extend([90 if role==\"user\" else 91]+tokens+[92])\n        flags.extend([False]+[role==\"assistant\"]*(len(tokens)+1))\n    return [t if ok else -100 for t,ok in zip(ids[1:],flags[:-1])]\n",
        [["双轮",[[["user",[1]],["assistant",[2]]]],[-100,-100,-100,2,92]],["空助手",[[["assistant",[]]]],[92]],["单用户",[[["user",[1,2]]]],[-100,-100,-100]],["仅助手",[[["assistant",[3,4]]]],[3,4,92]],["空对话",[[]],[]]]
    ),
    ("post-training",1,3):make(
        "有效标签的稳定交叉熵",
        "实现 masked_ce(logits,labels)。logits 是每位置有限分数列表，labels 为对应类别下标或 -100。返回有效位置的平均负对数概率，全部忽略时返回 None。",
        "logsumexp 先减最大值；分母只计有效标签。",
        "masked_ce",
        "def masked_ce(logits,labels):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def masked_ce(logits,labels):\n    import math\n    losses=[]\n    for row,label in zip(logits,labels):\n        if label==-100:\n            continue\n        m=max(row)\n        losses.append(m-row[label]+math.log(sum(math.exp(v-m) for v in row)))\n    return sum(losses)/len(losses) if losses else None\n",
        "def masked_ce(logits,labels):\n    import math\n    losses=[]\n    for row,label in zip(logits,labels):\n        if label==-100:\n            continue\n        m=max(row)\n        losses.append(m-row[label]+math.log(sum(math.exp(v-m) for v in row)))\n    return sum(losses)/len(labels) if labels else None\n",
        [["掩码归一化",[[[0,0],[0,0]],[0,-100]],0.6931471805599453],["单类别",[[[1000]],[0]],0],["大分数",[[[1000,1000]],[1]],0.6931471805599453],["全忽略",[[[1,2]],[-100]],None],["四候选",[[[0,0,0,0]],[3]],1.3862943611198906]]
    ),
    ("post-training",3,2):make(
        "LoRA 参数预算",
        "实现 adapter_params(din,dout,rank)。维度为正整数。返回无 bias 的 A/B 两个低秩矩阵可训练参数数目，不计冻结 W。",
        "A 为 rank×din，B 为 dout×rank。",
        "adapter_params",
        "def adapter_params(din,dout,rank):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def adapter_params(din,dout,rank):\n    return rank*(din+dout)\n",
        "def adapter_params(din,dout,rank):\n    return din*dout\n",
        [["非方阵",[12,10,2],44],["rank1",[12,10,1],22],["方阵",[8,8,2],32],["最小",[1,1,1],2],["大维度",[4096,4096,8],65536]]
    ),
    ("post-training",3,3):make(
        "任意秩 LoRA 合并权重",
        "实现 merge_lora(w,a,b,alpha)。w 为 dout×din，a 为 rank×din，b 为 dout×rank，rank>0。返回 W+(alpha/rank)*B*A 的新矩阵，不修改原权重。",
        "按输出行、输入列做低秩内积，再缩放一次。",
        "merge_lora",
        "def merge_lora(w,a,b,alpha):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def merge_lora(w,a,b,alpha):\n    rank=len(a)\n    return [[v+alpha/rank*sum(b[i][k]*a[k][j] for k in range(rank)) for j,v in enumerate(row)] for i,row in enumerate(w)]\n",
        "def merge_lora(w,a,b,alpha):\n    rank=len(a)\n    return [[v+alpha*sum(b[i][k]*a[k][j] for k in range(rank)) for j,v in enumerate(row)] for i,row in enumerate(w)]\n",
        [["rank2 缩放",[[[1,0],[0,1]],[[1,0],[0,1]],[[2,0],[0,2]],2],[[3,0],[0,3]]],["rank1",[[[1,2]],[[2,3]],[[4]],1],[[9,14]]],["零初始化",[[[1,2]],[[3,4]],[[0]],2],[[1,2]]],["零 alpha",[[[2]],[[3]],[[4]],0],[[2]]],["非方阵",[[[1],[2]],[[2],[3]],[[1,0],[0,1]],2],[[3],[5]]]]
    ),
    ("post-training",4,2):make(
        "INT4 反量化及奇数补位",
        "实现 unpack(packed,count,scale)。每字节高位 nibble 在前，code 0..14 表示 q=code-7。count 为真实元素数，忽略补位；scale>0。返回反量化列表。",
        "先拆高低 nibble，再截断真实 count。",
        "unpack",
        "def unpack(packed,count,scale):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def unpack(packed,count,scale):\n    codes=[]\n    for v in packed:\n        codes.extend([v//16,v%16])\n    return [(c-7)*scale for c in codes[:count]]\n",
        "def unpack(packed,count,scale):\n    codes=[]\n    for v in packed:\n        codes.extend([v//16,v%16])\n    return [(c-7)*scale for c in codes]\n",
        [["两端",[[14],2,1],[-7,7]],["奇数",[[151],1,1],[2]],["零",[[119],2,0.5],[0,0]],["缩放",[[134],2,0.5],[0.5,-0.5]],["空",[[],0,1],[]]]
    ),
    ("post-training",4,3):make(
        "分组 INT4 元数据成本",
        "实现 group_bytes(n,group)。n 为非负权重数，group 为正整数。每组独立打包 ceil(size/2) 字节，并额外计4字节 scale。返回总字节数，不计其他元数据。",
        "末尾残组独立计算，奇数分组不能跨组共用 nibble。",
        "group_bytes",
        "def group_bytes(n,group):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def group_bytes(n,group):\n    return sum((min(group,n-i)+1)//2+4 for i in range(0,n,group))\n",
        "def group_bytes(n,group):\n    return (n+1)//2+4*((n+group-1)//group)\n",
        [["整组",[8,4],12],["奇数组",[6,3],12],["残组",[7,3],17],["单元素",[7,1],35],["空",[0,4],0]]
    ),
    ("post-training",5,2):make(
        "成对偏好稳定负对数似然",
        "实现 pair_nll(delta)。delta 为 chosen-rejected 奖励差，有限数值。返回 -log(sigmoid(delta))，不溢出。",
        "使用 softplus(-delta) 的稳定形式。",
        "pair_nll",
        "def pair_nll(delta):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def pair_nll(delta):\n    import math\n    return max(-delta,0)+math.log1p(math.exp(-abs(delta)))\n",
        "def pair_nll(delta):\n    import math\n    return max(delta,0)+math.log1p(math.exp(-abs(delta)))\n",
        [["平局",[0],0.6931471805599453],["正差",[2],0.1269280110429725],["负差",[-2],2.1269280110429727],["大正",[1000],0],["大负",[-1000],1000]]
    ),
    ("post-training",5,3):make(
        "奖励模型独立留出排序",
        "实现 rank_audit(pairs,wq,wl)。pairs 每项为 (chosen,rejected)，特征均为 (质量,长度)。返回 [严格正确数,平局数,错误数]，不将平局计为正确。",
        "按差值计算每对；仅同一偏好对比较。",
        "rank_audit",
        "def rank_audit(pairs,wq,wl):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def rank_audit(pairs,wq,wl):\n    out=[0,0,0]\n    for c,r in pairs:\n        d=wq*(c[0]-r[0])+wl*(c[1]-r[1])\n        out[0 if d>0 else 1 if d==0 else 2]+=1\n    return out\n",
        "def rank_audit(pairs,wq,wl):\n    out=[0,0,0]\n    for c,r in pairs:\n        d=wq*(c[0]-r[0])+wl*(c[1]-r[1])\n        out[0 if d>=0 else 2]+=1\n    return out\n",
        [["质量正确",[[[[1,0],[0,1]]],2,0],[1,0,0]],["长度反转",[[[[1,0],[0,6]]],2,1],[0,0,1]],["平局",[[[[1,1],[0,0]]],0,0],[0,1,0]],["混合",[[[[1,0],[0,0]],[[0,0],[0,0]],[[0,0],[1,0]]],1,0],[1,1,1]],["空",[[],1,1],[0,0,0]]]
    ),
    ("post-training",6,2):make(
        "DPO 响应序列相对偏好差",
        "实现 margin(pc,pr,rc,rr)。四项均为完整响应 token log-prob 列表，可不同长度；返回当前 chosen/rejected 的 log-prob 和之差减参考策略对应差值，不含 prompt。",
        "使用序列求和而不是按长度平均。",
        "margin",
        "def margin(pc,pr,rc,rr):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def margin(pc,pr,rc,rr):\n    return sum(pc)-sum(pr)-sum(rc)+sum(rr)\n",
        "def margin(pc,pr,rc,rr):\n    return sum(pc)/len(pc)-sum(pr)/len(pr)-sum(rc)/len(rc)+sum(rr)/len(rr)\n",
        [["等策略",[[-2],[-3],[-2],[-3]],0],["不同长度",[[-1,-1],[-3],[-2,-2],[-3]],2],["参考偏好",[[-2],[-3],[-1],[-4]],-2],["空响应",[[],[],[],[]],0],["负差",[[-3,-2],[-1],[-2],[-1]],-3]]
    ),
    ("post-training",6,3):make(
        "DPO 批次平均损失",
        "实现 dpo_batch(rows,beta)。rows 每项为 (policy_chosen,policy_rejected,reference_chosen,reference_rejected) 的序列 log-prob 和；beta>=0，返回逐对稳定 DPO 损失的算术平均，空批返回 None。",
        "逐对先计算相对 margin 和 softplus，再平均，不可先平均 margin。",
        "dpo_batch",
        "def dpo_batch(rows,beta):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def dpo_batch(rows,beta):\n    import math\n    if not rows:\n        return None\n    xs=[-beta*((pc-pr)-(rc-rr)) for pc,pr,rc,rr in rows]\n    return sum(max(x,0)+math.log1p(math.exp(-abs(x))) for x in xs)/len(xs)\n",
        "def dpo_batch(rows,beta):\n    import math\n    if not rows:\n        return None\n    x=sum(-beta*((pc-pr)-(rc-rr)) for pc,pr,rc,rr in rows)/len(rows)\n    return max(x,0)+math.log1p(math.exp(-abs(x)))\n",
        [["零差",[[[-1,-2,-1,-2]],1],0.6931471805599453],["正负对称",[[[-1,-3,-1,-1],[-3,-1,-1,-1]],1],1.1269280110429725],["beta0",[[[-1,-3,-1,-1]],0],0.6931471805599453],["大负差",[[[-1001,-1,-1,-1]],1],1000],["空",[[],1],None]]
    ),
    ("post-training",7,2):make(
        "Bernoulli 策略期望梯度",
        "实现 expected_grad(p,r0,r1)。p 为动作1概率，theta 为 logit。奖励 r0/r1 固定，返回 dE[R]/dtheta。",
        "E[R]=(1-p)r0+p*r1，dp/dtheta=p(1-p)。",
        "expected_grad",
        "def expected_grad(p,r0,r1):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def expected_grad(p,r0,r1):\n    return p*(1-p)*(r1-r0)\n",
        "def expected_grad(p,r0,r1):\n    return r1-r0\n",
        [["公平硬币",[0.5,0,1],0.25],["奖励逆转",[0.5,2,0],-0.5],["相同奖励",[0.3,4,4],0],["确定动作",[1,0,4],0],["偏斜概率",[0.25,1,5],0.75]]
    ),
    ("post-training",7,3):make(
        "REINFORCE 估计量解析方差",
        "实现 grad_variance(p,r0,r1,baseline)。对固定 Bernoulli bandit，动作0/1 的 score 分别 -p 与 1-p，估计量为 score*(reward-baseline)。返回两点分布总体方差。",
        "先计算两个可能估计值与加权均值，再计算加权平方偏差。",
        "grad_variance",
        "def grad_variance(p,r0,r1,baseline):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def grad_variance(p,r0,r1,baseline):\n    g0=-p*(r0-baseline)\n    g1=(1-p)*(r1-baseline)\n    mu=(1-p)*g0+p*g1\n    return (1-p)*(g0-mu)**2+p*(g1-mu)**2\n",
        "def grad_variance(p,r0,r1,baseline):\n    g0=-p*(r0-baseline)\n    g1=(1-p)*(r1-baseline)\n    return (1-p)*g0*g0+p*g1*g1\n",
        [["无基线",[0.5,0,1,0],0.0625],["最优基线",[0.5,0,1,0.5],0],["过大基线",[0.5,0,1,1.5],0.25],["确定动作",[1,0,1,0],0],["常量奖励",[0.5,2,2,0],1]]
    ),
    ("post-training",8,2):make(
        "多步 GAE 反向递推",
        "实现 gae_at(rewards,values,gamma,lam,index)。values 长度为 rewards+1，末值为合法 bootstrap，index 有效。返回指定步优势，使用 delta=r+gamma*Vnext-V 与反向 GAE 递推。",
        "末端之后优势为0；不能遗漏 gamma*lambda 的后续贡献。",
        "gae_at",
        "def gae_at(rewards,values,gamma,lam,index):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def gae_at(rewards,values,gamma,lam,index):\n    adv=0\n    for i in range(len(rewards)-1,index-1,-1):\n        adv=rewards[i]+gamma*values[i+1]-values[i]+gamma*lam*adv\n    return adv\n",
        "def gae_at(rewards,values,gamma,lam,index):\n    return rewards[index]+gamma*values[index+1]-values[index]\n",
        [["原课",[[0,1],[0.2,0.4,0],0.9,0.8,0],0.592],["末步",[[0,1],[0.2,0.4,0],0.9,0.8,1],0.6],["lambda0",[[0,1],[0.2,0.4,0],0.9,0,0],0.16],["bootstrap",[[1],[0,2],0.5,1,0],2],["三步",[[1,1,1],[0,0,0,0],1,1,0],3]]
    ),
    ("post-training",8,3):make(
        "PPO 批次 actor loss",
        "实现 actor_loss(ratios,advantages,eps)。等长非空列表，ratio>0，0<=eps<1。返回负的平均 clipped surrogate；只计算 actor 项。",
        "对每项按优势符号取原始与裁剪乘积较小者，求均值再取负。",
        "actor_loss",
        "def actor_loss(ratios,advantages,eps):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def actor_loss(ratios,advantages,eps):\n    return -sum(min(r*a,max(1-eps,min(1+eps,r))*a) for r,a in zip(ratios,advantages))/len(ratios)\n",
        "def actor_loss(ratios,advantages,eps):\n    return -sum(max(1-eps,min(1+eps,r))*a for r,a in zip(ratios,advantages))/len(ratios)\n",
        [["正负",[[1.5,0.5],[2,-2],0.2],-0.4],["负优势高比",[[1.5],[-2],0.2],3],["正优势低比",[[0.5],[2],0.2],-1],["零优势",[[1.5],[0],0.2],0],["内部",[[1,1],[2,-1],0.2],-0.5]]
    ),
    ("post-training",9,2):make(
        "按 prompt 隔离组内优势",
        "实现 grouped_adv(groups,g,i,eps)。groups 是多个 prompt 的非空奖励列表，g/i 是合法组与成员下标，eps>0。只在指定组计算总体均值和标准差，返回标准化优势。",
        "不要将不同 prompt 的奖励拼接归一化。",
        "grouped_adv",
        "def grouped_adv(groups,g,i,eps):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def grouped_adv(groups,g,i,eps):\n    r=groups[g]\n    m=sum(r)/len(r)\n    std=(sum((x-m)**2 for x in r)/len(r))**0.5\n    return (r[i]-m)/(std+eps)\n",
        "def grouped_adv(groups,g,i,eps):\n    r=[x for group in groups for x in group]\n    m=sum(r)/len(r)\n    std=(sum((x-m)**2 for x in r)/len(r))**0.5\n    return (groups[g][i]-m)/(std+eps)\n",
        [["组间偏移",[[[0,2],[100,102]],0,1,1],0.5],["第二组",[[[0,2],[100,102]],1,0,1],-0.5],["常量组",[[[0,0],[2,4]],0,1,1],0],["单成员",[[[5],[0,2]],0,0,1],0],["不同尺度",[[[2,6],[0,1]],0,1,0.5],0.8]]
    ),
    ("post-training",9,3):make(
        "GRPO 分组裁剪代理目标",
        "实现 group_objective(groups,ratios,eps,clip)。groups 为各 prompt 的非空奖励列表，ratios 同形状且正数，eps>0，0<=clip<1。每组先标准化奖励优势，再求该组 mean(min(r*A,clamp(r)*A))，最后等权平均各组。此为教学目标，不含 KL 或 token loss。",
        "先组内归一化，再有符号裁剪；组均值等权，不把所有响应混合平均。",
        "group_objective",
        "def group_objective(groups,ratios,eps,clip):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def group_objective(groups,ratios,eps,clip):\n    scores=[]\n    for rewards,rs in zip(groups,ratios):\n        m=sum(rewards)/len(rewards)\n        std=(sum((v-m)**2 for v in rewards)/len(rewards))**0.5\n        a=[(v-m)/(std+eps) for v in rewards]\n        scores.append(sum(min(r*x,max(1-clip,min(1+clip,r))*x) for r,x in zip(rs,a))/len(a))\n    return sum(scores)/len(scores)\n",
        "def group_objective(groups,ratios,eps,clip):\n    scores=[]\n    for rewards,rs in zip(groups,ratios):\n        m=sum(rewards)/len(rewards)\n        std=(sum((v-m)**2 for v in rewards)/len(rewards))**0.5\n        a=[(v-m)/(std+eps) for v in rewards]\n        scores.extend(min(r*x,max(1-clip,min(1+clip,r))*x) for r,x in zip(rs,a))\n    return sum(scores)/len(scores)\n",
        [["裁剪正负",[[[0,2]],[[0.5,1.5]],1,0.2],0.1],["无偏移",[[[0,2]],[[1,1]],1,0.2],0],["不同组大小",[[[0,2],[7]],[[0.5,1.5],[1]],1,0.2],0.05],["恒定奖励",[[[4,4]],[[2,0.1]],1,0.2],0],["不利比率",[[[0,2]],[[1.5,0.5]],1,0.2],-0.25]]
    ),
})

TIERED_EXERCISES.update({
    ("ai-infra",4,2):make(
        "GEMM 算术强度",
        "实现 intensity(m,n,k,b)。维度及元素字节数均为正整数，计算 2mnk FLOPs 除以 b(mk+kn+mn) 最小字节流量，返回 FLOPs/B。假定不读旧 C。",
        "计入输入 A/B 和输出 C，不能只计权重。",
        "intensity",
        "def intensity(m,n,k,b):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def intensity(m,n,k,b):\n    return 2*m*n*k/(b*(m*k+k*n+m*n))\n",
        "def intensity(m,n,k,b):\n    return 2*m*n*k/(b*k*n)\n",
        [["最小",[1,1,1,2],0.3333333333333333],["方阵",[1024,1024,1024,2],341.3333333333333],["单行",[1,4,4,2],0.6666666666666666],["四字节",[4,4,4,4],0.6666666666666666],["非方阵",[2,3,4,1],1.8461538461538463]]
    ),
    ("ai-infra",4,3):make(
        "算子串行时间下界",
        "实现 roof_time(ops,peak,bw)。ops 是 (FLOPs,bytes) 列表，peak 为 FLOPs/s，bw 为 B/s，均为正数；每算子理想时间下界 max(F/peak,Q/bw)，串行相加。返回秒数，不代表实测。",
        "每个算子独立取瓶颈后相加，不把所有流量与计算合并取最大。",
        "roof_time",
        "def roof_time(ops,peak,bw):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def roof_time(ops,peak,bw):\n    return sum(max(f/peak,q/bw) for f,q in ops)\n",
        "def roof_time(ops,peak,bw):\n    return max(sum(f for f,q in ops)/peak,sum(q for f,q in ops)/bw)\n",
        [["混合瓶颈",[[[100,1],[1,100]],100,100],2],["计算受限",[[[200,10]],100,100],2],["带宽受限",[[[1,50]],100,10],5],["空算子",[[],100,10],0],["均衡",[[[100,10],[50,5]],100,10],1.5]]
    ),
    ("ai-infra",6,2):make(
        "训练显存分项字节账本",
        "实现 training_bytes(params,grad,master,activation,workspace)。BF16 权重2 B/参数，梯度 grad B/参数，Adam 两个 FP32 状态8 B/参数，master 为布尔值、启用时4 B/参数。activation/workspace 为字节。返回总字节数。",
        "所有参数以相同口径计数；额外空间只加一次。",
        "training_bytes",
        "def training_bytes(params,grad,master,activation,workspace):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def training_bytes(params,grad,master,activation,workspace):\n    return params*(2+grad+8+(4 if master else 0))+activation+workspace\n",
        "def training_bytes(params,grad,master,activation,workspace):\n    return params*(2+grad+8)+activation+workspace\n",
        [["完整Adam",[100,2,True,10,20],1630],["无master",[100,2,False,10,20],1230],["FP32梯度",[10,4,True,0,0],180],["无参数",[0,2,True,20,5],25],["7B账本",[7000000000,2,True,0,0],112000000000]]
    ),
    ("ai-infra",6,3):make(
        "训练容量规划上限",
        "实现 max_params(budget,activation,workspace,grad,master)。输入均为字节或布尔，采用单 rank 未分片 BF16+Adam 假设；返回预算内最多完整参数数，固定开销超预算返回0。",
        "先减固定开销，再按每参数字节向下取整。",
        "max_params",
        "def max_params(budget,activation,workspace,grad,master):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def max_params(budget,activation,workspace,grad,master):\n    return max(0,budget-activation-workspace)//(2+grad+8+(4 if master else 0))\n",
        "def max_params(budget,activation,workspace,grad,master):\n    return budget//(2+grad+8+(4 if master else 0))\n",
        [["恰好",[160,0,0,2,True],10],["固定开销",[160,20,20,2,True],7],["超预算",[10,12,0,2,False],0],["无master",[120,0,0,2,False],10],["不足一参数",[15,0,0,2,True],0]]
    ),
    ("ai-infra",7,2):make(
        "DDP 局部梯度缩放",
        "实现 scaled_local(sums,counts,index)。每 rank 有局部梯度和及正样本数，index 合法。为默认等权梯度平均准备正确的局部梯度：返回 world_size*S_index/sum(counts)。",
        "等权平均前将每个 rank 归一化到全局样本总数。",
        "scaled_local",
        "def scaled_local(sums,counts,index):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def scaled_local(sums,counts,index):\n    return len(sums)*sums[index]/sum(counts)\n",
        "def scaled_local(sums,counts,index):\n    return sums[index]/counts[index]\n",
        [["原例rank0",[[-4,36],[1,3],0],-2],["原例rank1",[[-4,36],[1,3],1],18],["单rank",[[10],[5],0],2],["等样本",[[4,8],[2,2],1],4],["三rank",[[2,3,4],[1,2,3],2],2]]
    ),
    ("ai-infra",7,3):make(
        "跨微批次全局梯度累积",
        "实现 accumulated_grad(batches)。每项 (sums,counts) 为某微批次各 rank 的梯度和及正样本数；至少一批，返回所有批次所有样本的全局均值。只做数学归一化，不实现同步协议。",
        "累计全部梯度和与样本数，最后除一次；不可平均每批均值。",
        "accumulated_grad",
        "def accumulated_grad(batches):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def accumulated_grad(batches):\n    return sum(sum(s) for s,c in batches)/sum(sum(c) for s,c in batches)\n",
        "def accumulated_grad(batches):\n    return sum(sum(s)/sum(c) for s,c in batches)/len(batches)\n",
        [["不等批",[[[[2],[1]],[[12],[3]]]],3.5],["单批",[[[[-4,36],[1,3]]]],8],["抵消",[[[[2],[1]],[[-2],[1]]]],0],["三批",[[[[1],[1]],[[2],[1]],[[3],[1]]]],2],["多rank",[[[[1,3],[1,2]],[[6,10],[2,3]]]],2.5]]
    ),
    ("ai-infra",8,2):make(
        "TP 列分片输出拼接",
        "实现 gather_columns(parts)。parts 是按全局列顺序排列的 rank 局部输出矩阵，具有相同行数，允许不同列宽；返回完整矩阵。",
        "每个 token 行按 rank 顺序拼接，不能沿 token 轴追加。",
        "gather_columns",
        "def gather_columns(parts):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def gather_columns(parts):\n    return [sum((part[i] for part in parts),[]) for i in range(len(parts[0]))]\n",
        "def gather_columns(parts):\n    return [row for part in parts for row in part]\n",
        [["两rank",[[[[1],[2]],[[3,4],[5,6]]]],[[1,3,4],[2,5,6]]],["单rank",[[[[1,2],[3,4]]]],[[1,2],[3,4]]],["一行",[[[[1]],[[2]],[[3]]]],[[1,2,3]]],["空行",[[[],[]]],[]],["不等宽",[[[[1,2]],[[3]]]],[[1,2,3]]]]
    ),
    ("ai-infra",8,3):make(
        "TP 行分片矩阵前向",
        "实现 tp_forward(xs,ws,bias)。xs 为各 rank 的一维输入分片，ws 为对应 input×output 权重分片；全部维度合法。返回 Y 的各输出分量，最后加入一次 bias。",
        "逐 rank 计算局部 xW，再归约同一输出列。",
        "tp_forward",
        "def tp_forward(xs,ws,bias):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def tp_forward(xs,ws,bias):\n    return [v+sum(sum(a*row[j] for a,row in zip(x,w)) for x,w in zip(xs,ws)) for j,v in enumerate(bias)]\n",
        "def tp_forward(xs,ws,bias):\n    return [sum(v+sum(a*row[j] for a,row in zip(x,w)) for x,w in zip(xs,ws)) for j,v in enumerate(bias)]\n",
        [["首分量",[[[1,2],[3,4]],[[[1],[2]],[[3],[4]]],[1]],[31]],["双输出",[[[2],[3]],[[[1,2]],[[4,5]]],[1,-1]],[15,18]],["单rank",[[[1,2]],[[[1,0],[0,1]]],[3,4]],[4,6]],["零权重",[[[1],[2]],[[[0]],[[0]]],[5]],[5]],["非等分",[[[2],[1,3]],[[[1]],[[2],[4]]],[0]],[16]]]
    ),
    ("ai-infra",9,2):make(
        "理想流水线 Stage 时序",
        "实现 start_tick(stage,microbatch)。stage 和 microbatch 为从0开始的非负整数；每个 stage 前向占一个时隙，无通信，返回该单元开始 tick。",
        "依赖来自前一 stage 与前一个 microbatch。",
        "start_tick",
        "def start_tick(stage,microbatch):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def start_tick(stage,microbatch):\n    return stage+microbatch\n",
        "def start_tick(stage,microbatch):\n    return stage*microbatch\n",
        [["起点",[0,0],0],["首微批",[3,0],3],["首stage",[0,7],7],["一般",[3,7],10],["第二微批",[1,1],2]]
    ),
    ("ai-infra",9,3):make(
        "非均衡流水线完工时间",
        "实现 pipeline_finish(durations,microbatches)。durations 为各 stage 正整数耗时，microbatches 为非负整数。每个 stage 同时只能处理一个微批，每个微批依次通过 stage，无通信、仅前向。返回全部完成时刻；零微批返回0。",
        "每个微批在 stage 的开始时刻取本 stage 上一批完成与前一 stage 当前批完成的最大值。",
        "pipeline_finish",
        "def pipeline_finish(durations,microbatches):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def pipeline_finish(durations,microbatches):\n    done=[0]*len(durations)\n    for _ in range(microbatches):\n        for j,d in enumerate(durations):\n            done[j]=max(done[j],done[j-1] if j else 0)+d\n    return done[-1] if microbatches else 0\n",
        "def pipeline_finish(durations,microbatches):\n    return sum(durations)*microbatches\n",
        [["均衡",[[1,1,1,1],8],11],["慢stage",[[1,3,2],4],15],["单stage",[[3],4],12],["单微批",[[2,3,4],1],9],["零微批",[[1,2],0],0]]
    ),
    ("ai-infra",10,2):make(
        "ZeRO 持久状态分项",
        "实现 state_bytes(params,ranks,stage)。参数数可被 ranks 整除，BF16 权重和梯度各2B，优化器加 master 12B。返回 [权重,梯度,优化器状态] 每rank持久字节，stage 为0..3。",
        "stage1 分优化器，stage2 加梯度，stage3 再加权重。",
        "state_bytes",
        "def state_bytes(params,ranks,stage):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def state_bytes(params,ranks,stage):\n    return [2*params//(ranks if stage>=3 else 1),2*params//(ranks if stage>=2 else 1),12*params//(ranks if stage>=1 else 1)]\n",
        "def state_bytes(params,ranks,stage):\n    return [2*params//ranks,2*params//ranks,12*params//ranks]\n",
        [["stage0",[80,8,0],[160,160,960]],["stage1",[80,8,1],[160,160,120]],["stage2",[80,8,2],[160,20,120]],["stage3",[80,8,3],[20,20,120]],["单rank",[10,1,3],[20,20,120]]]
    ),
    ("ai-infra",10,3):make(
        "ZeRO-3 临时聚合容量约束",
        "实现 zero3_fit(params,ranks,layer,activation,budget)。params 可整除 ranks，layer 为最大层参数数，activation/budget 为字节。持久16B/参数理想分片，ranks>1 时保守另加完整 BF16 层2B/参数。返回 [总预算字节,剩余预算字节]，负数表示不足。",
        "不要漏掉临时完整层；ranks=1 不另计 gather。",
        "zero3_fit",
        "def zero3_fit(params,ranks,layer,activation,budget):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def zero3_fit(params,ranks,layer,activation,budget):\n    need=16*params//ranks+(2*layer if ranks>1 else 0)+activation\n    return [need,budget-need]\n",
        "def zero3_fit(params,ranks,layer,activation,budget):\n    need=16*params//ranks+activation\n    return [need,budget-need]\n",
        [["原课",[8000000000,8,1000000000,4000000000,24000000000],[22000000000,2000000000]],["不足",[80,4,20,0,300],[360,-60]],["单rank",[10,1,5,10,200],[170,30]],["恰好",[80,8,10,0,180],[180,0]],["零激活",[8,2,2,0,100],[68,32]]]
    ),
    ("ai-infra",11,2):make(
        "逻辑环分片 SUM 归约",
        "实现 reduced_chunk(vectors,rank)。vectors 为 P 个等长整数向量，长度可整除 P；rank 合法。返回该 rank 最终拥有的完整归约分片。此为结果账本，不模拟真实传输。",
        "按 rank 取连续 chunk，并对所有 rank 的同一位置求和。",
        "reduced_chunk",
        "def reduced_chunk(vectors,rank):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def reduced_chunk(vectors,rank):\n    size=len(vectors[0])//len(vectors)\n    return [sum(v[j] for v in vectors) for j in range(rank*size,(rank+1)*size)]\n",
        "def reduced_chunk(vectors,rank):\n    size=len(vectors[0])//len(vectors)\n    return vectors[rank][rank*size:(rank+1)*size]\n",
        [["原例0",[[[1,2,3,4],[10,20,30,40]],0],[11,22]],["原例1",[[[1,2,3,4],[10,20,30,40]],1],[33,44]],["三rank",[[[1,2,3],[4,5,6],[7,8,9]],1],[15]],["单rank",[[[2,3]],0],[2,3]],["抵消",[[[1,2],[-1,-2]],0],[0]]]
    ),
    ("ai-infra",11,3):make(
        "多次 Ring 通信时间账本",
        "实现 ring_time(payloads,ranks,bw,latency)。payloads 每项字节数可整除 ranks，bw 为每rank B/s，latency 为每轮固定秒数；每次集合通信串行、单向理想环。返回发送时间+轮启动开销总秒数，非实测。",
        "每次两阶段共2(P-1)轮，每轮发送 N/P 字节。",
        "ring_time",
        "def ring_time(payloads,ranks,bw,latency):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def ring_time(payloads,ranks,bw,latency):\n    return sum(2*(ranks-1)*(n/ranks/bw+latency) for n in payloads)\n",
        "def ring_time(payloads,ranks,bw,latency):\n    return sum(2*(ranks-1)*n/ranks/bw for n in payloads)\n",
        [["单次",[[1024],8,128,1],28],["双次",[[128,256],2,64,0.5],8],["单rank",[[128],1,64,1],0],["空",[[],4,64,1],0],["零固定延迟",[[90],3,30,0],4]]
    ),
    ("ai-infra",13,2):make(
        "Paged KV 尾部碎片",
        "实现 block_waste(tokens,block)。tokens 是各独立请求的非负预留 token 数，block 为正整数。返回各请求块内未用 token 槽数总和；0 token 不分块。",
        "分别向上取整，不能合并独立请求尾块。",
        "block_waste",
        "def block_waste(tokens,block):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def block_waste(tokens,block):\n    return sum(((n+block-1)//block)*block-n for n in tokens)\n",
        "def block_waste(tokens,block):\n    return ((sum(tokens)+block-1)//block)*block-sum(tokens)\n",
        [["两尾块",[[1,1],16],30],["整块",[[16,32],16],0],["原例",[[33,80],16],15],["零token",[[0,1],4],3],["空",[[],4],0]]
    ),
    ("ai-infra",13,3):make(
        "分页分配与释放账本",
        "实现 pool_trace(capacity,block,events)。events 每项为 (alloc/free,id,tokens)，alloc 的 id 当前未占用，free 的 id 已占用；若 alloc 容量不足拒绝且不修改账本，free 释放该 id 原占块数（忽略 tokens）。返回 [成功分配次数,拒绝次数,最终空闲块,峰值已占块]。",
        "维护请求到块数的字典；拒绝不改变状态；free 不能按传入 token 重算。",
        "pool_trace",
        "def pool_trace(capacity,block,events):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def pool_trace(capacity,block,events):\n    live={}\n    used=peak=ok=bad=0\n    for op,rid,n in events:\n        if op==\"free\":\n            used-=live.pop(rid)\n        else:\n            need=(n+block-1)//block\n            if used+need>capacity:\n                bad+=1\n                continue\n            live[rid]=need\n            used+=need\n            peak=max(peak,used)\n            ok+=1\n    return [ok,bad,capacity-used,peak]\n",
        "def pool_trace(capacity,block,events):\n    live={}\n    used=peak=ok=bad=0\n    for op,rid,n in events:\n        if op==\"free\":\n            live.pop(rid)\n        else:\n            need=(n+block-1)//block\n            if used+need>capacity:\n                bad+=1\n                continue\n            live[rid]=need\n            used+=need\n            peak=max(peak,used)\n            ok+=1\n    return [ok,bad,capacity-used,peak]\n",
        [["复用",[2,4,[["alloc","a",8],["free","a",0],["alloc","b",8]]],[2,0,0,2]],["拒绝",[1,4,[["alloc","a",5]]],[0,1,1,0]],["空",[4,16,[]],[0,0,4,0]],["释放",[4,4,[["alloc","a",3],["free","a",0]]],[1,0,4,1]],["独立请求",[2,4,[["alloc","a",1],["alloc","b",1],["alloc","c",1]]],[2,1,0,2]]]
    ),
    ("ai-infra",14,2):make(
        "命名空间前缀树节点数",
        "实现 trie_nodes(entries)。entries 为 (namespace,tokens) 列表，namespace 为字符串，tokens 为整数列表。每个命名空间独立，返回所有非空不同前缀节点数，不计根。",
        "用 (namespace, tuple(tokens[:i])) 去重；不同命名空间不能共享节点。",
        "trie_nodes",
        "def trie_nodes(entries):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def trie_nodes(entries):\n    return len({(ns,tuple(t[:i])) for ns,t in entries for i in range(1,len(t)+1)})\n",
        "def trie_nodes(entries):\n    return len({tuple(t[:i]) for ns,t in entries for i in range(1,len(t)+1)})\n",
        [["原课分支",[[["a",[1,2,3,4]],["a",[1,2,8]]]],5],["隔离",[[["a",[1]],["b",[1]]]],2],["重复",[[["a",[1,2]],["a",[1,2]]]],2],["空前缀",[[["a",[]]]],0],["空缓存",[[]],0]]
    ),
    ("ai-infra",14,3):make(
        "顺序请求前缀复用账本",
        "实现 cache_trace(requests)。每项 (namespace,tokens)，namespace 为字符串。初始空缓存，每请求仅复用同身份此前完整序列的最长共同前缀，处理完后插入完整序列。返回 [累计命中 token,累计请求 token]，不模拟物理KV、驱逐或真实授权。",
        "按请求顺序处理；命中只能来自以前的同 namespace 前缀，不能匹配后缀。",
        "cache_trace",
        "def cache_trace(requests):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def cache_trace(requests):\n    seen=set()\n    hits=total=0\n    for ns,t in requests:\n        total+=len(t)\n        hits+=max((i for i in range(1,len(t)+1) if (ns,tuple(t[:i])) in seen),default=0)\n        seen.update((ns,tuple(t[:i])) for i in range(1,len(t)+1))\n    return [hits,total]\n",
        "def cache_trace(requests):\n    seen=set()\n    hits=total=0\n    for ns,t in requests:\n        total+=len(t)\n        hits+=max((i for i in range(1,len(t)+1) if tuple(t[:i]) in seen),default=0)\n        seen.update(tuple(t[:i]) for i in range(1,len(t)+1))\n    return [hits,total]\n",
        [["分支",[[["a",[1,2,3]],["a",[1,2,4]]]],[2,6]],["身份",[[["a",[1,2]],["b",[1,2]]]],[0,4]],["重复",[[["a",[1]],["a",[1]],["a",[1]]]],[2,3]],["后缀",[[["a",[1,2]],["a",[2]]]],[0,3]],["空",[[]],[0,0]]]
    ),
    ("ai-infra",18,2):make(
        "共享块与私有块容量账本",
        "实现 capacity_fit(requests,capacity,block,shared)。requests 每项 (prompt,generation,hit)，hit<=prompt 且命中 token 已由常驻 shared 块覆盖；capacity/shared 为块数，block 为正整数。各请求独立预留 ceil((prompt+generation-hit)/block) 私有块。返回 [总块数,剩余块数]，负数表示超预算。",
        "共享块只计一次，各请求独立向上取整。",
        "capacity_fit",
        "def capacity_fit(requests,capacity,block,shared):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def capacity_fit(requests,capacity,block,shared):\n    need=shared+sum((p+g-h+block-1)//block for p,g,h in requests)\n    return [need,capacity-need]\n",
        "def capacity_fit(requests,capacity,block,shared):\n    need=sum((p+g-h+block-1)//block for p,g,h in requests)\n    return [need,capacity-need]\n",
        [["默认A/B",[[[8,4,4],[6,2,4]],5,4,1],[4,1]],["超过容量",[[[8,2,0]],2,4,1],[4,-2]],["空请求",[[],5,4,1],[1,4]],["零共享",[[[1,1,0],[1,1,0]],2,4,0],[2,0]],["舍入",[[[4,1,4]],2,4,1],[2,0]]]
    ),
    ("ai-infra",18,3):make(
        "容量约束 FIFO 连续批处理",
        "实现 schedule_finish(requests,capacity,slots,block,shared)。requests 为按 arrival 排序的 (arrival,prompt,generation,hit)，generation>=1，hit<=prompt。每请求私有块预算 ceil((prompt+generation-hit)/block)，保证单请求可接纳；capacity>=shared、slots>0、block>0。每 tick 开始仅按 FIFO 队首接纳，容量与槽位均足够才进入；每活跃请求每 tick 消耗一个未缓存 prefill/decode 单位，完成时释放私有块供下一 tick 使用。返回 [最终完成时刻,峰值占用块数]，空请求返回 [0,shared]。仅离散教学模型。",
        "活跃列表保存 (剩余工作,占块数)；队首阻塞不绕行；峰值含常驻块。",
        "schedule_finish",
        "def schedule_finish(requests,capacity,slots,block,shared):\n    # TODO: 实现函数\n    raise NotImplementedError\n",
        "def schedule_finish(requests,capacity,slots,block,shared):\n    t=i=0\n    active=[]\n    peak=shared\n    while i<len(requests) or active:\n        if not active and i<len(requests):\n            t=max(t,requests[i][0])\n        used=shared+sum(b for rem,b in active)\n        while i<len(requests) and requests[i][0]<=t and len(active)<slots:\n            a,p,g,h=requests[i]\n            work=p+g-h\n            need=(work+block-1)//block\n            if used+need>capacity:\n                break\n            active.append((work,need))\n            used+=need\n            i+=1\n        peak=max(peak,used)\n        active=[(rem-1,b) for rem,b in active if rem>1]\n        t+=1\n    return [t,peak]\n",
        "def schedule_finish(requests,capacity,slots,block,shared):\n    t=0\n    peak=shared\n    for a,p,g,h in requests:\n        work=p+g-h\n        t=max(t,a)+work\n        peak=max(peak,shared+(work+block-1)//block)\n    return [t,peak]\n",
        [["原课默认",[[[0,8,4,4],[0,6,2,4],[1,8,2,0],[2,4,1,4]],5,2,4,1],[18,5]],["双槽",[[[0,1,1,0],[0,1,1,0]],2,2,4,0],[2,2]],["容量限制",[[[0,1,1,0],[0,1,1,0]],1,2,4,0],[4,1]],["空",[[],5,2,4,1],[0,1]],["迟到",[[[5,0,1,0]],2,1,4,0],[6,1]]]
    ),
})
