"""Core AI teaching cards; reuse the Math Studio derivation and quiz widgets."""
import html
import json
from pathlib import Path
from pedagogy import concept, derivation, quiz

H=html.escape
ROOT=Path(__file__).resolve().parent

def control(label,lo,hi,step,value):
    return f'<label>{H(label)} <output>{value}</output><input type="range" min="{lo}" max="{hi}" step="{step}" value="{value}"></label>'

def lab(g):
    kind=g["lab"]
    if kind=="attention":
        controls=control("第二个 query 的第一维（第二维固定为 1）",0,10,.1,0)+'<label><input type="checkbox" checked> 启用因果掩码</label>'
    elif kind=="transformer":
        stages=["输入 X","第一次 LayerNorm","Head 1","Head 2","拼接与输出投影","第一残差 U","第二次 LayerNorm","FFN 增量","最终输出 Y"]
        controls=control("FFN 增量缩放",0,2,.1,1)+'<label>计算阶段<select data-ai-stage>'+''.join(f'<option value="{i}">{H(s)}</option>' for i,s in enumerate(stages))+'</select></label>'
    elif kind=="bpe":
        controls=control("训练合并轮数",0,8,1,8)+'<label>测试文本<select data-bpe-sample><option>low lower</option><option>slow</option><option>低🧠</option><option value="">空字符串</option></select></label>'
    elif kind=="rope":
        controls=control("Query 位置 m",0,110,1,0)+control("Key 位置 n",0,110,1,5)
    elif kind=="kv-cache":
        controls=control("总序列长度 T",1,32,1,7)+control("当前 chunk 长度 C",1,32,1,3)+'<label>KV heads<select data-kv-heads><option>4</option><option>2</option><option>1</option></select></label><label>每元素字节<select data-kv-bytes><option>4</option><option>2</option></select></label>'
    elif kind=="lora":
        controls=control("rank r",1,2,1,2)+control("alpha",0,8,1,4)+control("B 的缩放（0=初始化）",0,1,.1,1)
    elif kind=="dpo":
        controls=control("chosen logit 增量（rejected 同量减少）",-4,4,.1,0)+control("偏好尺度 beta",0,2,.1,.4)
    elif kind=="ppo":
        controls=control("概率比 rho",.1,3,.1,1.5)+control("有符号优势 A",-2,2,.5,2)+control("裁剪 epsilon",0,.5,.05,.2)+control("折扣 gamma",0,1,.1,.9)+control("GAE lambda",0,1,.1,.8)
    elif kind=="roofline":
        controls=control("矩阵 M",1,2048,1,1024)+control("矩阵 N",1,2048,1,1024)+control("矩阵 K",1,2048,1,1024)+control("每元素字节",2,4,2,2)+control("假设峰值 TFLOP/s",10,200,10,100)+control("假设带宽 GB/s",100,2000,100,1000)
    elif kind=="training-memory":
        controls=control("参数量（十亿）",0,32,.5,7)+control("梯度字节",2,4,2,2)+control("激活预算 GiB",0,32,1,0)+control("额外 workspace / 通信 / 余量 GiB",0,32,1,0)+control("单卡容量 GiB",8,192,8,64)+'<label><input type="checkbox" checked> 独立 FP32 master weight</label>'
    elif kind=="batching":
        controls=control("并行请求槽位",1,4,1,2)+control("A 请求 Prefill 工作量",1,8,1,4)+control("A 请求生成 token 数",1,10,1,5)
    elif kind=="ddp":
        controls=control("rank 0 的样本数（全局共 4 个）",1,3,1,1)+control("当前权重 w",0,2,.25,1)
    elif kind=="tp":
        controls=control("切分点（维度 4）",1,3,1,2)+'<label>切分方式<select data-tp-mode><option value="column">列切分 / 输出维</option><option value="row">行切分 / 输入维</option></select></label><label><input type="checkbox" checked> 加 bias（一次）</label>'
    elif kind=="pp":
        controls=control("流水线 stage 数 P",1,8,1,4)+control("微批次数 M",1,32,1,8)
    elif kind=="ring":
        controls=control("参与 rank 数 P",2,8,1,4)+control("理论分片字节数",128,1024,128,256)+control("通信轮次（0 为初始）",0,14,1,0)
    elif kind=="zero":
        controls=control("参数量（十亿）",1,16,1,8)+control("分片指数 e（world size=2^e）",0,4,1,3)+control("最大完整层参数量（十亿）",0,16,.5,1)+control("激活预算 GB",0,32,1,4)+control("额外空间 GB",0,32,1,0)+control("单卡容量 GB（十进制）",8,192,8,24)
    elif kind=="paged":
        controls=control("物理块池容量",2,16,1,8)+control("A prompt tokens",1,128,1,33)+control("B prompt tokens",1,128,1,80)+control("C 首次 prompt tokens",1,128,1,1)+control("C 重试 prompt tokens",1,128,1,48)+control("每请求额外生成预留 tokens",0,32,16,0)+control("操作步骤（0–5）",0,5,1,3)
    elif kind=="prefix":
        controls=control("租户（0=a，1=b）",0,1,1,0)+control("模型（0=v1，1=v2）",0,1,1,0)+control("Adapter（0=a，1=b）",0,1,1,0)+'<label>查询 token 序列<select data-ai-stage>'+''.join(f'<option value="{i}">{H(v)}</option>' for i,v in enumerate(["[1,2,3,9]","[1,2,8,9]","[1,2,3,4]","[9,2,3,4]","[1,2]","[1,9,3,4]"]))+'</select></label><label><input type="checkbox" checked> 插入共享分支 [1,2,8]</label>'
    elif kind=="serving":
        controls=control("KV 块池（每块 4 个 token 槽）",2,12,1,5)+control("活跃请求槽位",1,4,1,2)+control("回放时隙",0,40,1,18)+'<label><input type="checkbox" checked> 启用兼容身份的预热共享前缀（常驻 1 块）</label><label>C 请求身份<select data-ai-stage><option value="0">不同 Adapter（不能复用）</option><option value="1">相同身份（可复用）</option></select></label>'
    elif kind=="sft":
        controls=control("轮次（0=单轮，1=双轮）",0,1,1,1)+control("预测位置上限",4,20,1,16)+control("助手正确目标 logit（教学分布）",0,3,1,0)+'<label><input type="checkbox" checked> 仅监督助手正文与 EOS</label>'
    elif kind=="qlora":
        controls=control("每组权重数",1,7,1,7)+control("第6项 1.4 的离群值倍率",0,5,1,1)+'<label><input type="checkbox"> 全零权重边界</label>'
    elif kind=="reward":
        controls=control("正确性权重", -2,4,1,2)+control("长度权重",-2,2,1,0)+control("共同 bias",-5,5,1,0)
    elif kind=="reinforce":
        controls=control("策略参数 theta",-3,3,.1,.7)+control("动作无关基线 b",-.5,1.5,.1,0)
    elif kind=="grpo":
        controls=''.join(control(f"回答 {i+1} 奖励",0,1,.1,v) for i,v in enumerate([1,0,1,0]))
    return f'<div class="math-lab" data-core-ai="{kind}"><p>先预测变化，再调整参数。{H(g.get("model_note","默认设置与原 Notebook 数值一致。"))}</p><div data-ai-controls hidden>{controls}<button type="button" data-ai-reset>重置</button></div><div class="ai-visual" data-ai-visual></div><p data-ai-result aria-live="polite">启用 JavaScript 查看交互计算，或运行原 Notebook。</p><p class="muted">{H(g["boundary"])}</p></div>'

def sections(module,number):
    rows=json.loads((ROOT/"core_ai_guides.json").read_text(encoding="utf-8"))
    g=next((row for row in rows if (row["module"],row["number"])==(module,number)),None)
    if g is None: return [],[]
    start=[quiz(g,"pre"),concept(g),derivation(g),f'<h3>手算示范</h3><p>{H(g["worked"])}</p>',lab(g)]
    end=[quiz(g,"post"),f'<p>{H(g["exercise"])}</p><details><summary>参考答案</summary><p>{H(g["answer"])}</p></details><p><strong>适用边界：</strong>{H(g["boundary"])}</p>']
    return [f'<section class="slide"><h2>原理图解与分步计算</h2>{"".join(start)}</section>'],[f'<section class="slide"><h2>课后检测与迁移</h2>{"".join(end)}</section>']
