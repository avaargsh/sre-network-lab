"""Deterministic fixture regression; not a model quality or latency benchmark."""
import json
import re
from pathlib import Path
from .clients import ServiceError
from .rag import build_rag, fixture_search, fixture_summary

CASES=Path(__file__).resolve().parents[1]/"fixtures"/"rag_eval.json"

def evaluate(cases):
    results=[]
    for mode in ("classic","agentic"):
        for case in cases:
            fault=case.get("fault")
            def search(q,k):
                if fault=="empty": return []
                if fault=="timeout": raise ServiceError("fixture timeout")
                rows=fixture_search(q,k)
                return rows[:1] if fault=="partial" else rows
            def summarize(q,rows):
                return "unsupported [unlisted-id]" if fault=="fake_citation" else fixture_summary(q,rows)
            out=build_rag(search,summarize,agentic=mode=="agentic").invoke({
                "question":case["question"],"authorized":case["authorized"]})
            ids=set(re.findall(r"\[([^\[\]]+)\]",out["answer"]))
            passed=out["status"]==case["status"] and ids==set(case["citations"])
            results.append({"mode":mode,"id":case["id"],"status":out["status"],"attempts":out.get("attempts",0),"pass":passed})
    return {"scope":"synthetic fixture regression","passed":sum(r["pass"] for r in results),"total":len(results),"results":results}

if __name__=="__main__":
    report=evaluate(json.loads(CASES.read_text()))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(0 if report["passed"]==report["total"] else 1)
