"""Isolated incident replays: observe a symptom, then compare a controlled recovery.

All data, identities and credentials are synthetic. Only case 02 starts a temporary
loopback HTTP server. Cases with SQLite use temporary directories; no live API.
A rejection/clarification can be the correct outcome, not a software defect.
"""
import argparse
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from operator import add
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.errors import InvalidUpdateError
from langgraph.graph import START, END, StateGraph
from langgraph.types import Command

from .capstones import research_graph
from .clients import Evidence, OpenAICompatible, ServiceError, WeKnoraClient
from .model_tools import ModelToolDecision
from .persistence import approval_graph, memory_graph
from .project_domain import government_answer
from .project_service import Identity, ProjectService, TurnConflict
from .rag import build_rag, fixture_search, fixture_summary
from .react import build_react


class Counter(TypedDict):
    value: int

class SumCounter(TypedDict):
    value: Annotated[int, add]


def parallel(recovery):
    finished=[]
    g=StateGraph(SumCounter if recovery else Counter)
    g.add_node("left",lambda s:{"value":1})
    g.add_node("right",lambda s:{"value":2})
    def finish(s):
        finished.append(s["value"])
        return {}
    g.add_node("finish",finish)
    g.add_edge(START,"left")
    g.add_edge(START,"right")
    g.add_edge(["left","right"],"finish")
    g.add_edge("finish",END)
    try:
        result=g.compile().invoke({"value":0})
    except InvalidUpdateError:
        return {"exception":"InvalidUpdateError","finished":bool(finished)}
    return {"exception":None,"value":result["value"],"finished":len(finished)==1}


def http_auth(recovery):
    statuses=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def do_POST(self):
            payload=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            ok=(self.path=="/api/v1/knowledge-search" and
                self.headers.get("X-API-Key")=="fixture-approved" and
                payload.get("knowledge_base_ids")==["hr"])
            status=200 if ok else 403
            data={"success":ok,"data":[{"id":"fixture-1","knowledge_base_id":"hr",
                "knowledge_title":"教学资料","content":"合成假期政策"}] if ok else []}
            raw=json.dumps(data).encode()
            statuses.append(status)
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
    with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            client=WeKnoraClient(f"http://127.0.0.1:{server.server_port}",
                                "fixture-approved" if recovery else "fixture-denied")
            try:
                rows=client.knowledge_search("年假",["hr"])
                error=None
            except ServiceError as exc:
                rows=[]
                error=str(exc)
        finally:
            server.shutdown()
            thread.join(timeout=5)
    return {"http_status":statuses[-1] if statuses else None,"error":error,"evidence_count":len(rows)}


def citation(recovery):
    supplied=[{"id":"doc-1","content":"合成依据"}]
    returned=[]
    def transport(url,headers,payload):
        ids=["doc-1" if recovery else "unknown"]
        returned.extend(ids)
        return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps(
            {"answer":"合成结论","citation_ids":ids})}}]}
    model=OpenAICompatible("https://example.invalid","fixture","fixture",transport)
    try:
        model.structured_summary("q",supplied)
        status="accepted"
    except ServiceError:
        status="rejected"
    return {"status":status,"supplied_ids":[x["id"] for x in supplied],"returned_ids":returned}


def empty_rag(recovery):
    searches=[]; generations=[]
    def search(q,kbs):
        searches.append(q)
        # Simulated index not ready vs ready; same request and authorization.
        return fixture_search(q,kbs) if recovery else []
    def summarize(q,rows):
        generations.append(len(rows))
        return fixture_summary(q,rows)
    result=build_rag(search=search,summarize=summarize).invoke({"question":"年假","authorized":["hr"]})
    return {"status":result["status"],"search_calls":len(searches),"model_calls":len(generations),
            "evidence_count":len(result.get("evidence",[]))}


def scope(recovery):
    searched=[]
    def search(q,kbs):
        searched.append(list(kbs))
        return fixture_search(q,kbs)
    request={"question":"年假" if recovery else "年假和报销","authorized":["hr"]}
    result=build_rag(search=search).invoke(request)
    return {"status":result["status"],"searched_kbs":searched,"authorized":request["authorized"]}


def tool_allowlist(recovery):
    attempted=[]
    def transport(url,headers,payload):
        if payload["messages"][-1]["role"]=="tool":
            return {"choices":[{"finish_reason":"stop","message":{"content":"5"}}]}
        name="add_numbers" if recovery else "unregistered"
        attempted.append(name)
        return {"choices":[{"finish_reason":"tool_calls","message":{"content":None,
            "tool_calls":[{"type":"function","id":"call-1","function":{
                "name":name,"arguments":json.dumps({"a":2,"b":3})}}]}}]}
    model=OpenAICompatible("https://example.invalid","fixture","fixture",transport)
    # Stream actual node updates so failure evidence includes any tool results emitted
    # before the adapter rejects an invalid call; do not infer from the exception alone.
    messages=[]; final=None
    status="incomplete"
    try:
        for event in build_react(ModelToolDecision(model),max_rounds=3).stream(
            {"messages":[("user","2+3")],"rounds":0},stream_mode="updates"):
            for update in event.values():
                if isinstance(update,dict):
                    for m in update.get("messages",[]):
                        if isinstance(m,ToolMessage):
                            messages.append(str(m.content))
                        elif isinstance(m,AIMessage) and not m.tool_calls:
                            final=str(m.content)
        if final=="5":
            status="answered"
    except ServiceError:
        status="rejected"
    return {"status":status,"tool_messages":messages,"attempted_tool":attempted[0],"final":final}


def memory_scope(recovery):
    original={"configurable":{"thread_id":"original"}}
    selected=original if recovery else {"configurable":{"thread_id":"different"}}
    with TemporaryDirectory() as tmp:
        db=str(Path(tmp)/"checkpoint.sqlite")
        with SqliteSaver.from_conn_string(db) as saver:
            memory_graph(saver).invoke({"messages":["first"]},original)
        with SqliteSaver.from_conn_string(db) as saver:
            graph=memory_graph(saver)
            history=graph.invoke({"messages":["new"]},selected)["messages"]
            original_history=graph.get_state(original).values["messages"]
    return {"history":history,"original_history":original_history,"same_thread":selected==original}


def quality_budget(recovery):
    checks=[]; queries=[]
    def search(q,kbs):
        queries.append(q)
        content="合成证据：包含适用条件" if recovery and len(queries)==2 else "合成证据：缺少要求"
        return [Evidence("fixture-1","hr","教学资料",content)]
    def grade(q,rows):
        accepted=any("包含适用条件" in r["content"] for r in rows)
        checks.append(accepted)
        return accepted
    result=build_rag(search=search,agentic=True,grade=grade).invoke({"question":"年假","authorized":["hr"]})
    return {"status":result["status"],"attempts":result["attempts"],"quality_checks":checks,
            "distinct_queries":len(set(queries))}


def approval(recovery):
    decision="approved" if recovery else "rejected"
    with TemporaryDirectory() as tmp:
        ck=str(Path(tmp)/"checkpoint.sqlite"); db=Path(tmp)/"tickets.sqlite"
        cfg={"configurable":{"thread_id":"demo-approval"}}
        def tickets():
            if not db.exists():
                return 0
            with sqlite3.connect(db) as conn:
                return conn.execute("select count(*) from tickets").fetchone()[0]
        with SqliteSaver.from_conn_string(ck) as saver:
            paused=approval_graph(saver,str(db)).invoke({"operation_id":"synthetic-ticket"},cfg)
        before=tickets()
        with SqliteSaver.from_conn_string(ck) as saver:
            result=approval_graph(saver,str(db)).invoke(Command(resume=decision),cfg)
        after=tickets()
    return {"paused":bool(paused.get("__interrupt__")),"before_tickets":before,
            "decision":decision,"after_tickets":after,"status":result["status"]}


def supervisor(recovery):
    result=research_graph(research=lambda topic,attempt: ["教学证据"] if recovery and attempt==2 else []).invoke(
        {"topic":"合成研究"})
    return {"report":result["report"],"attempts":result["attempts"],"evidence_count":len(result["evidence"])}


def policy_scope(recovery):
    with TemporaryDirectory() as tmp:
        service=ProjectService(Path(tmp))
        identity=Identity("fixture","student")
        sid=service.create_session(identity,"government")["session_id"]
        first=service.turn(identity,sid,0,"居住证",{"as_of":"2026-12-19"})
        # An explicit synthetic region reply satisfies the missing slot; an ambiguous
        # reply does not justify inventing a jurisdiction.
        second=service.turn(identity,sid,1,"示例市",{}) if recovery else service.turn(identity,sid,1,"居住证",{})
    result=second["result"]
    expired=government_answer({"topics":["居住证"],"region":"示例市","as_of":"2028-01-01"})
    return {"first_status":first["result"]["status"],"first_missing":first["result"]["missing"],"status":result["status"],
            "citation_ids":[p["id"] for p in result["citations"]],"turn":second["turn"],
            "expired_status":expired["status"]}


def stale_revision(recovery):
    with TemporaryDirectory() as tmp:
        service=ProjectService(Path(tmp))
        identity=Identity("fixture","student")
        sid=service.create_session(identity,"jobs")["session_id"]
        service.turn(identity,sid,0,"SRE",{"role":"SRE","city":"示例市","degree":"大专","years":4,
                    "skills":["Linux","Kubernetes"]})
        before=service.session(identity,sid)["turn"]
        try:
            result=service.turn(identity,sid,before if recovery else 0,"",{"min_salary":15})
            status=result["result"]["status"]
        except TurnConflict:
            status="conflict"
        current=service.session(identity,sid)
    return {"status":status,"turn_before":before,"turn_after":current["turn"],
            "min_salary":current["fields"].get("min_salary"),
            "matched_ids":[j["id"] for j in current["result"]["jobs"]],
            "excluded_sre_b":next(j["reasons"] for j in current["result"]["excluded"] if j["id"]=="job-sre-b")}


CASES={
    "01":("parallel state", "real LangGraph",parallel),
    "02":("knowledge search HTTP", "real loopback HTTP; synthetic server",http_auth),
    "03":("structured answer", "injected model response; real validator",citation),
    "04":("RAG pipeline", "real LangGraph; simulated index readiness",empty_rag),
    "05":("scope and routing", "real LangGraph; fixed authorized fixture",scope),
    "06":("tool selection", "real LangGraph and ToolNode; injected model",tool_allowlist),
    "07":("memory checkpoint", "real SQLite and LangGraph; reopened connections",memory_scope),
    "08":("quality and retry", "real LangGraph; scripted quality gate",quality_budget),
    "09":("human approval", "real SQLite and interrupt; synthetic separate decisions",approval),
    "10":("research and evaluation", "real LangGraph; scripted evidence source",supervisor),
    "11":("policy dialogue", "real SQLite and LangGraph; fictional policies",policy_scope),
    "12":("job revision", "real SQLite and LangGraph; fictional profiles",stale_revision),
}


def replay(lesson,stage):
    if stage not in ("incident","recovery"):
        raise ValueError("unknown stage")
    name,boundary,run=CASES[lesson]
    return {"lesson":lesson,"stage":stage,"component":name,"boundary":boundary,
            "evidence":run(stage=="recovery")}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson",required=True,choices=CASES)
    parser.add_argument("--stage",choices=("incident","recovery"),default="incident")
    args=parser.parse_args()
    print(json.dumps(replay(args.lesson,args.stage),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
