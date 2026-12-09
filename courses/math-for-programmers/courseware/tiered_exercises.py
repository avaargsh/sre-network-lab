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
