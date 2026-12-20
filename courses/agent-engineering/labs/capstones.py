"""Lessons 10–12: bounded scripted collaboration, synthetic public service/jobs."""
from typing import TypedDict
from langgraph.graph import START, END, StateGraph
from .rag import build_rag

class Research(TypedDict, total=False):
    topic: str
    evidence: list[str]
    attempts: int
    status: str
    report: str

def research_graph(research=None):
    source=research or (lambda topic, attempt: [f"教学资料:{topic}"])
    def investigate(s):
        attempts=s.get("attempts",0)+1
        return {"evidence":source(s["topic"],attempts),"attempts":attempts}
    def assess(s):
        return {"status":"sufficient" if s["evidence"] else "insufficient"}
    g=StateGraph(Research)
    g.add_node("supervisor",lambda s:{"attempts":0})
    g.add_node("researcher",investigate)
    g.add_node("evaluator",assess)
    g.add_node("writer",lambda s:{"report":"\n".join(s["evidence"])})
    g.add_node("hold",lambda s:{"report":"NOT_VERIFIED"})
    g.add_edge(START,"supervisor")
    g.add_edge("supervisor","researcher")
    g.add_edge("researcher","evaluator")
    g.add_conditional_edges("evaluator",lambda s:"writer" if s["status"]=="sufficient" else ("retry" if s["attempts"]<2 else "hold"),{"writer":"writer","retry":"researcher","hold":"hold"})
    g.add_edge("writer",END)
    g.add_edge("hold",END)
    return g.compile()

def government(question, region=None):
    if not region:
        return {"status":"clarify","answer":"请确认办理地区。"}
    if region!="示例市":
        return {"status":"no_evidence","answer":"仅有合成示例市资料，请核实真实当地官方信息。"}
    return build_rag().invoke({"question":question,"authorized":["government"]})

WEIGHTS={"skills":35,"experience":25,"duties":20,"credentials":10,"preferences":10}
def match_score(scores):
    if set(scores)!=set(WEIGHTS) or any(not isinstance(v,(int,float)) or isinstance(v,bool) or not 0<=v<=100 for v in scores.values()):
        raise ValueError("each dimension must have a score from 0 to 100")
    return sum(scores[k]*w/100 for k,w in WEIGHTS.items())

def recommend(profile, jobs):
    missing=[k for k in ("role","city","degree") if not profile.get(k)]
    if missing:
        return {"status":"clarify","missing":missing}
    matches=[]
    for job in jobs:
        if job["city"]!=profile["city"] or job["role"]!=profile["role"] or profile["degree"] not in job["accepted_degrees"]:
            continue
        matches.append({"id":job["id"],"score":match_score(job["scores"]),"gap":job["gap"]})
    return {"status":"matched" if matches else "no_match","jobs":sorted(matches,key=lambda j:(-j["score"],j["id"]))}

if __name__=="__main__":
    print(research_graph().invoke({"topic":"SRE 检索证据"}))
    print(government("居住证怎么办","示例市"))
    print(recommend({"role":"SRE","city":"示例市","degree":"大专"},[
        {"id":"synthetic-1","role":"SRE","city":"示例市","accepted_degrees":["大专"],"scores":dict.fromkeys(WEIGHTS,80),"gap":"补充故障演练证据"}]))
