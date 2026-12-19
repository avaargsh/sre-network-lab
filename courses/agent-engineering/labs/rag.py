"""Lessons 03–05 and 08: real graph, fixture retrieval/summary by default."""
import json
import re
from pathlib import Path
from typing import TypedDict
from langgraph.graph import START, END, StateGraph
from .clients import Evidence, ServiceError

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "knowledge.json"
TOPICS = {"年假":"hr", "报销":"finance", "合同":"legal", "vpn":"it", "居住证":"government"}

def fixture_search(query, kb_ids):
    rows = [Evidence(**row) for row in json.loads(FIXTURE.read_text())]
    matched = {kb for key, kb in TOPICS.items() if key in query.lower()}
    return [r for r in rows if r.kb in kb_ids and r.kb in matched]

def fixture_summary(question, evidence):
    return "；".join(f'{row["content"]} [{row["id"]}]' for row in evidence)

class State(TypedDict, total=False):
    question: str
    authorized: list[str]
    selected: list[str]
    evidence: list[dict]
    answer: str
    status: str
    attempts: int
    query: str

def build_rag(search=fixture_search, summarize=fixture_summary, *, route=True, agentic=False, grade=None, rewrite_query=None):
    """Grade callback can reject insufficient evidence; never widens authorization."""
    graph = StateGraph(State)
    def classify(s):
        selected = list(dict.fromkeys(kb for key, kb in TOPICS.items() if key in s["question"].lower()))
        if not route:
            selected = list(s.get("authorized", []))
        if not selected:
            return {"selected": [], "status": "clarify"}
        if not set(selected) <= set(s.get("authorized", [])):
            return {"selected": [], "status": "denied"}
        return {"selected": selected, "status": "retrieving", "query": s["question"], "attempts": 0}
    def retrieve(s):
        try:
            rows = search(s["query"], s["selected"])
            if any(r.kb not in s["selected"] for r in rows):
                raise ServiceError("out-of-scope evidence")
            return {"evidence": [r.__dict__ for r in rows], "attempts": s["attempts"]+1, "status": "retrieved"}
        except ServiceError:
            return {"evidence": [], "status": "unavailable"}
    def rewrite(s):
        query=rewrite_query(s["question"],s["attempts"]) if rewrite_query else s["question"]+" 办理要求"
        if not isinstance(query,str) or not query.strip():
            return {"query":s["question"]}
        return {"query":query}
    def decide(s):
        if s["status"] == "unavailable":
            return "fallback"
        represented={row["kb"] for row in s["evidence"]}
        sufficient=bool(s["evidence"]) and (not route or set(s["selected"]) <= represented)
        if sufficient and (grade is None or grade(s["question"],s["evidence"])):
            return "answer"
        if agentic and s["attempts"] < 2:
            return "rewrite"
        return "fallback"
    def answer(s):
        try:
            result = summarize(s["question"], s["evidence"])
        except ServiceError:
            return {"answer": "模型服务暂不可用。", "status": "unavailable"}
        supplied = {r["id"] for r in s["evidence"]}
        cited = set(re.findall(r"\[([^\[\]]+)\]", result))
        if not cited or cited - supplied:
            return {"answer":"回答缺少有效引用，待人工复核。", "status":"unverified"}
        return {"answer":result, "status":"answered"}
    def fallback(s):
        reasons = {"denied":"无权访问对应知识库。","clarify":"请进一步说明业务问题。","unavailable":"知识服务暂不可用。"}
        return {"answer": reasons.get(s["status"],"未检索到充分证据。"),
                "status": s["status"] if s["status"] in reasons else "no_evidence"}
    for name, fn in (("classify",classify),("retrieve",retrieve),("rewrite",rewrite),("answer",answer),("fallback",fallback)):
        graph.add_node(name,fn)
    graph.add_edge(START,"classify")
    graph.add_conditional_edges("classify",lambda s:"retrieve" if s["selected"] else "fallback",
                                {"retrieve":"retrieve","fallback":"fallback"})
    graph.add_conditional_edges("retrieve",decide,{"answer":"answer","fallback":"fallback","rewrite":"rewrite"})
    graph.add_edge("rewrite","retrieve")
    graph.add_edge("answer",END)
    graph.add_edge("fallback",END)
    return graph.compile()

if __name__ == "__main__":
    import argparse, os
    from .clients import OpenAICompatible, WeKnoraClient
    p=argparse.ArgumentParser()
    p.add_argument("question")
    p.add_argument("--live", action="store_true", help="send question/evidence to authorized external APIs")
    p.add_argument("--agentic", action="store_true")
    a=p.parse_args()
    if a.live:
        client=WeKnoraClient(os.environ["WEKNORA_BASE_URL"],os.environ["WEKNORA_API_KEY"])
        model=OpenAICompatible(os.environ["MODEL_BASE_URL"],os.environ["MODEL_API_KEY"],os.environ["MODEL_NAME"])
        graph=build_rag(client.knowledge_search,model.summarize,route=False,agentic=a.agentic)
        allowed=[os.environ["WEKNORA_KB_ID"]]
    else:
        graph=build_rag(agentic=a.agentic)
        allowed=list(TOPICS.values())
    print(graph.invoke({"question":a.question,"authorized":allowed})["answer"])
