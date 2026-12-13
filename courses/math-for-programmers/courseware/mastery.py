"""One reviewed content record per lesson: worked examples and transfer exercises."""
import html
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
H=html.escape

def mastery():
    rows=json.loads((ROOT/"lesson_mastery.json").read_text(encoding="utf-8"))
    if [g["number"] for g in rows]!=list(range(1,19)):
        raise ValueError("expected exactly 18 ordered mastery records")
    return {g["number"]:g for g in rows}

def sections(number):
    g=mastery()[number]
    items="".join(f'<article class="mastery-exercise" data-mastery-exercise><h3>{H(x["level"])}</h3><p>{H(x["question"])}</p><details><summary>核对答案与思路</summary><p>{H(x["answer"])}</p></details></article>' for x in g["practice"])
    return [
        {"title":"学习目标与直觉","body":[f'<div class="mastery-note"><h3>{H(g["title"])}</h3><p>{H(g["intuition"])}</p><p><strong>学完应能解释：</strong>{H(g["objectives"])}</p></div>']},
        {"title":"跟着老师手算 · 完整示范","body":[f'<div data-worked-example><p>{H(g["worked"])}</p><p><strong>工程联系：</strong>{H(g["application"])}</p></div>']},
        {"title":"易错点 · 反例与适用条件","body":[f'<div data-misconception class="mastery-note"><p><strong>误区：</strong>{H(g["misconception"])}</p><p><strong>纠正：</strong>{H(g["correction"])}</p><p><strong>边界：</strong>{H(g["boundary"])}</p></div>']},
        {"title":"三级练习 · 从手算到独立编程","body":[f'<p class="muted">先独立作答，再展开参考答案。编程题在本课在线编辑器或本地 Notebook 中验证。</p>{items}']},
    ]

def narration(number):
    g=mastery()[number]
    tasks="\n\n".join(f"### {p['level']}\n\n题目：{p['question']}\n\n参考：{p['answer']}" for p in g["practice"])
    return f"""## 教师加讲 · 先建立直觉，再抽象

**学习目标：** {g['objectives']}

**可直接口述：** 同学们，这节课我们不要急着背公式。{g['intuition']} 我们先拿一个具体例子，逐个检查输入、运算和结果。{g['worked']} 到这里，请先暂停一下，用自己的语言解释这个例子为什么成立。

**易错点口述：** 一个很常见的误区是：{g['misconception']} {g['correction']} 请大家先给出一个反例，再用数学条件解释。这个概念并不是对所有情况都成立，我们需要记住：{g['boundary']}

**工程迁移：** {g['application']}。遇到真实工程问题时，先说明数据来源、单位、数学假设和验收指标，再决定是否采用这个模型。

## 分层练习与讲评

{tasks}

## 课堂收尾

请用一分钟讲清一个具体场景、一个数学关系、一个可验证结果和一个适用边界。如果只背出了公式，却不能解释参数变化后的结果，就回到手算与实验，再验证一次。
"""
