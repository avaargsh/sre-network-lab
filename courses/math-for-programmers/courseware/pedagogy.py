"""Shared teaching layer: escaped, local, static, usable without JavaScript."""
import html
import json
from pathlib import Path
from mastery import sections as mastery_sections, narration as mastery_narration

ROOT=Path(__file__).resolve().parent
H=html.escape

LABS={
    "fare": ("距离 x（km）",0,10,.5,5,"f(x)=10+2max(0,x−3)","前三公里水平，之后斜率为 2。"),
    "derivative": ("步长 h",.01,1,.01,.5,"Dₕf(3)=((3+h)²−9)/h","割线斜率随 h 变小接近切线斜率；本滑块不覆盖机器精度极限。"),
    "euler": ("时间步长 Δt",.1,2.2,.1,.5,"eₙ=(1−Δt)ⁿe₀","离散迭代以步数为横轴；Δt 变化时物理时间也变化。"),
    "bayes": ("先验故障率（%）",1,50,1,1,"P(F|A)=0.95p/(0.95p+0.05(1−p))","固定灵敏度 95%、误报率 5%，仅改变先验。"),
    "descent": ("学习率 η",.05,1.2,.05,.1,"xₙ=3−3(1−2η)ⁿ","仅针对二次函数 (x−3)²，从 x₀=0 出发。"),
    "poles": ("开环增益 K",1,16,1,4,"s=−1+K^(1/3)exp(j(π+2πk)/3)","三阶正增益单位负反馈算例；不能推广为一般 Nyquist 判据。"),
}


def guides():
    rows=json.loads((ROOT/"lesson_guides.json").read_text(encoding="utf-8"))
    if [r["number"] for r in rows]!=list(range(1,19)):
        raise ValueError("Expected 18 ordered lesson guides")
    return {r["number"]:r for r in rows}


def concept(g):
    nodes=''.join(f'<li><span>{i+1:02d}</span>{H(t)}</li>' for i,t in enumerate(g["diagram"]))
    return f'<figure class="concept" data-concept-map><figcaption>概念图 · {H(g["title"])}</figcaption><ol>{nodes}</ol><p>{H(g["hook"])}</p></figure>'


def derivation(g):
    rows=''.join(f'<li data-derive-step><span class="step-num">{i+1:02d}</span><span>{H(s)}</span></li>' for i,s in enumerate(g["steps"]))
    return f'''<div class="derivation" data-derivation><p class="muted">先预测下一步，再点击继续；关闭 JavaScript 时显示完整推导。</p>
<ol>{rows}</ol><div class="derive-controls" hidden><button type="button" data-prev-step>上一步</button><button type="button" data-next-step>下一步</button><button type="button" data-reset-step>重新开始</button><output data-step-count aria-live="polite"></output></div></div>'''


def quiz(g,phase):
    q=g[phase]
    group=f'quiz-{g["number"]:02d}-{phase}'
    options=''.join(f'<label class="quiz-option"><input type="radio" name="{group}" value="{i}"> {H(option)}</label>' for i,option in enumerate(q["options"]))
    return f'''<fieldset data-quiz data-correct="{q["correct"]}"><legend>{H(q["question"])}</legend>{options}
<button type="button" data-check-quiz hidden>检查答案</button><p data-quiz-feedback role="status"></p>
<details><summary>参考答案与解释</summary><p>{H(q["options"][q["correct"]])}。{H(q["explanation"])}</p></details></fieldset>'''


def interactive(g):
    kind=g["lab"]
    if kind is None:
        return ""
    label,lo,hi,step,value,formula,note=LABS[kind]
    return f'''<div class="math-lab" data-math-lab="{kind}">
<p><strong>{H(formula)}</strong></p><p>{H(note)}</p>
<div data-lab-controls hidden><label>{H(label)} <output data-lab-value>{value}</output>
<input type="range" data-lab-input min="{lo}" max="{hi}" step="{step}" value="{value}"></label>
<button type="button" data-reset-lab>重置</button></div>
<svg class="lab-graph" viewBox="0 0 500 260" role="img" aria-label="{H(label,quote=True)} 变化的模型图"><g data-lab-drawing></g></svg>
<p data-lab-result aria-live="polite">使用支持 JavaScript 的浏览器操作；也可在 Notebook 中修改参数。</p>
</div>'''


def teaching_sections(n):
    g=guides()[n]
    sections=[
        {"title":"课前诊断 · 先回答再学习","body":[quiz(g,"pre")]},
        {"title":"概念图 · 从直觉到模型","body":[concept(g)]},
        {"title":"逐步推导 · 每次只揭示一步","body":[derivation(g)]},
    ]
    if g["lab"]:
        sections.append({"title":"交互实验 · 拖动参数","body":[interactive(g)]})
    end=[
        {"title":"课后检测与练习","body":[quiz(g,"post"),f'<p><strong>动手练习：</strong>{H(g["exercise"])}</p><details><summary>参考答案</summary><p>{H(g["solution"])}</p></details>']},
        {"title":"视频授课 · 讲师备课","body":[f'<p>{H(g["narration"])}</p><p><a href="guides/lesson-{n:02d}.md" download>下载分段口述稿与录制提示</a></p><p class="muted">这是分段讲授稿和课堂互动提示，不是逐字 30 分钟录音脚本。</p>']},
    ]
    extra=mastery_sections(n)
    sections.insert(1,extra[0])
    sections.extend(extra[1:3])
    end.insert(1,extra[3])
    return sections,end


def write_guides(destination):
    directory=destination/"guides"
    directory.mkdir(exist_ok=True)
    for n,g in guides().items():
        steps="\n".join(f"{i+1}. {s}" for i,s in enumerate(g["steps"]))
        text=f"""# 第 {n:02d} 讲 · {g['title']}

## 00–03 分钟：开场与预测
讲述：{g['hook']}

提问：{g['pre']['question']}（先记录听众答案，不立即揭晓。）

## 03–08 分钟：图解
投屏概念图：{' → '.join(g['diagram'])}。请学员复述每个环节的输入与输出。

## 08–15 分钟：公式推导
每次揭示一步，下一步先请学员预测。
{steps}

## 15–25 分钟：实验与口述
{g['narration']}

屏幕切换到 Notebook，先预测、再运行断言，记录结果；不要将教学数值当生产实测。

## 25–30 分钟：验收
提问：{g['post']['question']}
答案：{g['post']['options'][g['post']['correct']]}。{g['post']['explanation']}

课后实践：{g['exercise']}
参考：{g['solution']}

让学员用一分钟复述问题、数学假设、推导结果和适用边界。

> 备课提示：这是分段讲授稿，时间含板书、代码运行和互动，不是逐字录音全文。
"""
        (directory/f"lesson-{n:02d}.md").write_text(text+"\n"+mastery_narration(n),encoding="utf-8")


def projects_body():
    assignments=[
        ("阶段一 · 数值与几何（01–07）","分段计费与数值可靠性",
         "实现分段函数、Decimal 金额计算、二分阈值求解及二维旋转；输出函数图与边界断言。",
         "负输入拒绝；金额按明确舍入规则；异号区间保持；旋转长度误差在容差内。"),
        ("阶段二 · 变化与线性代数（08–12）","一阶动态系统与数值误差",
         "对一阶响应进行 Euler 仿真，用中心差分核验斜率、积分估计累积量并验证矩阵旋转。",
         "比较相同物理时间的步长误差；区分稳定性与精度；记录解析与数值误差。"),
        ("阶段三 · 决策、信号与建模（13–18）","合成监控数据分析",
         "生成可复现告警与延迟数据，计算 Bayes 后验和全局 P95；提取合成波形频谱，训练回归并独立留出评估。",
         "明确概率与分位数口径；验证 DFT/IDFT；报告训练与留出 MSE；不声称真实生产效果。"),
    ]
    cards=''.join(f'<section class="slide"><p class="eyebrow">{H(stage)}</p><h2>{H(title)}</h2><p>{H(task)}</p><p><strong>验收：</strong>{H(gate)}</p><p><strong>交付：</strong>Notebook、参数表、图解、断言日志及 60 秒口述。</p><p><a href="projects/project-{i}.ipynb" download>下载参考 Notebook</a> · <a href="projects/project-{i}.py" download>下载 Python 源码</a></p></section>' for i,(stage,title,task,gate) in enumerate(assignments,1))
    return f'<main id="main" class="home"><h1>阶段综合实验</h1><p>三个阶段项目提供完整参考实验源码与验收清单。建议先独立完成，再核对参考实现。</p>{cards}<a href="index.html">返回 Math Studio</a></main>'


def learning_body():
    modules=[
        ("Math Studio","18 讲 · 本站完整数学模块","index.html","可在线阅读"),
        ("AI Foundations","11 讲 · 经典 AI","https://github.com/avaargsh/sre-network-lab/tree/main/courses/ai-foundations","仓库课程"),
        ("Deep Learning Studio","16 讲 · 神经网络","https://github.com/avaargsh/sre-network-lab/tree/main/courses/deep-learning","仓库课程"),
        ("LLM Studio","13 讲 · GPT 与推理","https://github.com/avaargsh/sre-network-lab/tree/main/courses/llm-studio","仓库课程"),
        ("Post-Training Studio","12 讲 · SFT、DPO、GRPO","https://github.com/avaargsh/sre-network-lab/tree/main/courses/post-training","仓库课程"),
        ("AI Infra Studio","18 讲 · GPU 与平台","https://github.com/avaargsh/sre-network-lab/pull/31","候选 PR，尚未合并"),
    ]
    cards=''.join(f'<section class="module"><div class="module-head"><h2>{H(title)}</h2><p>{H(desc)}</p><p class="muted">{H(state)}</p><a href="{H(url,quote=True)}">课程入口 →</a></div></section>' for title,desc,url,state in modules)
    return f'<main id="main" class="home"><h1>六大课程学习路线</h1><p>数学模块已集成网页，其他课程暂链接到仓库；这不是六门课程全部在线阅读或账号同步的站点。</p><div class="catalog">{cards}</div></main>'
