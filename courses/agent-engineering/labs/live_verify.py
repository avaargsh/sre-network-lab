"""Opt-in live acceptance, producing a redacted stage report and exit code.

No external calls without --live; chat requires an existing disposable session.
API success is not evidence of business correctness or production readiness.
"""
import argparse
import json
import os
import time
from langchain_core.messages import AIMessage, ToolMessage
from .clients import WeKnoraClient, OpenAICompatible, ServiceError
from .model_tools import ModelToolDecision
from .react import build_react

def run_checks(kb,query,allowed,expected_id,*,model=None,session=None,compare=False,negative_query=None):
    report={"scope":"authorized test services","stages":[]}
    def stage(name,fn):
        started=time.monotonic()
        try:
            detail=fn()
            report["stages"].append({"name":name,"status":"PASS","elapsed_ms":round((time.monotonic()-started)*1000),"detail":detail})
            return True
        except (ServiceError,ValueError,RuntimeError):
            # Do not emit server payload, credentials, query, endpoints or evidence.
            report["stages"].append({"name":name,"status":"FAIL","elapsed_ms":round((time.monotonic()-started)*1000)})
            return False
    def omit(name):
        report["stages"].append({"name":name,"status":"NOT_RUN"})
    evidence=[]
    def search():
        result=kb.search_report(query,allowed)
        evidence.extend(r.__dict__ for r in result.rows)
        if not any(r.id==expected_id for r in result.rows):
            raise ValueError("expected evidence absent")
        return {"expected_hit":True,"count":len(result.rows)}
    ok=stage("search_expected_evidence",search)
    def rerank_compare():
        a=kb.search_report(query,allowed,match_count=5,rerank_enabled=False)
        b=kb.search_report(query,allowed,match_count=5,rerank_enabled=True)
        if len(a.rows)>5 or len(b.rows)>5:
            raise ValueError("returned more than requested")
        # Compare measurements; neither ranking is declared superior from one example.
        return {"without_rerank_count":len(a.rows),"with_rerank_count":len(b.rows),
                "without_expected_hit":any(r.id==expected_id for r in a.rows),
                "with_expected_hit":any(r.id==expected_id for r in b.rows)}
    if compare: stage("retrieval_parameter_comparison",rerank_compare)
    else: omit("retrieval_parameter_comparison")
    def check_empty():
        if kb.search_report(negative_query,allowed).rows:
            raise ValueError("expected empty result")
        return {"count":0}
    if negative_query is not None: stage("empty_search",check_empty)
    else: omit("empty_search")
    def chat():
        result=kb.knowledge_chat(session,query,allowed)
        return {"events":result.event_count,"answer_nonempty":bool(result.text.strip())}
    if session is not None: stage("knowledge_chat_sse",chat)
    else: omit("knowledge_chat_sse")
    def structured():
        summary=model.structured_summary(query,evidence)
        if expected_id not in summary["citation_ids"]:
            raise ValueError("expected reference missing")
        return {"citation_count":len(summary["citation_ids"]),"expected_citation":True}
    if model is not None and ok: stage("structured_summary",structured)
    else: omit("structured_summary")
    def tools():
        result=build_react(ModelToolDecision(model),max_rounds=3).invoke({
            "messages":[("user","必须使用 add_numbers 工具计算 2+3，并回答结果。")],"rounds":0})
        calls={c["id"] for msg in result["messages"] if isinstance(msg,AIMessage) for c in msg.tool_calls
               if c["name"]=="add_numbers" and c["args"]=={"a":2,"b":3}}
        if not any(isinstance(msg,ToolMessage) and msg.tool_call_id in calls and str(msg.content)=="5" for msg in result["messages"]):
            raise ValueError("expected tool result absent")
        if result["messages"][-1].content=="工具调用预算耗尽":
            raise ValueError("tool loop budget exhausted")
        return {"expected_tool_result":True}
    if model is not None: stage("function_calling",tools)
    else: omit("function_calling")
    statuses={s["status"] for s in report["stages"]}
    report["status"]="FAIL" if "FAIL" in statuses else ("PARTIAL" if "NOT_RUN" in statuses else "PASS")
    return report

def main(argv=None,environ=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--live",action="store_true")
    p.add_argument("--query",required=True,help="synthetic test query only")
    p.add_argument("--expected-id",required=True,help="preverified synthetic evidence ID")
    p.add_argument("--compare",action="store_true")
    p.add_argument("--negative-query")
    p.add_argument("--model",action="store_true")
    p.add_argument("--chat",action="store_true",help="writes conversation history in preauthorized test session")
    args=p.parse_args(argv)
    if not args.live:
        p.error("explicit --live required; no request sent")
    env=os.environ if environ is None else environ
    try:
        kb=WeKnoraClient(env["WEKNORA_BASE_URL"],env["WEKNORA_API_KEY"])
        allowed=[env["WEKNORA_KB_ID"]]
        if not all(allowed): raise ValueError()
        session=env["WEKNORA_SESSION_ID"] if args.chat else None
        if args.chat and not session: raise ValueError()
        model=OpenAICompatible(env["MODEL_BASE_URL"],env["MODEL_API_KEY"],env["MODEL_NAME"]) if args.model else None
    except (KeyError,ValueError):
        p.error("required environment configuration missing")
    report=run_checks(kb,args.query,allowed,args.expected_id,model=model,session=session,
                      compare=args.compare,negative_query=args.negative_query)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 1 if report["status"]=="FAIL" else (2 if report["status"]=="PARTIAL" else 0)

if __name__=="__main__":
    raise SystemExit(main())
