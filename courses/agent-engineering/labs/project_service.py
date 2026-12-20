"""Single-process, durable two-capstone application service.

SQLite registry owns session authorization; LangGraph checkpoints own turn state.
Application preferences are explicitly persisted independently. No actual user data
or external service calls in this teaching app.
"""
from dataclasses import dataclass
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from threading import RLock
from typing import TypedDict
from uuid import uuid4
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import START, END, StateGraph
from .project_domain import validate_fields, parse_reply, detect_topics, government_answer, job_match

@dataclass(frozen=True)
class Identity:
    tenant: str
    user: str

class SessionNotFound(LookupError):
    pass

class TurnConflict(RuntimeError):
    pass

class State(TypedDict,total=False):
    app: str
    requested_turn: int
    turn: int
    message: str
    fields: dict
    updates: dict
    initial: dict
    result: dict

def project_graph(saver):
    def prepare(s):
        app=s["app"]
        fields=dict(s.get("fields",s.get("initial",{})))
        reply=parse_reply(app,s["message"])
        fields.update(reply)
        fields.update(s["updates"])
        if app=="government" and "topics" not in s["updates"]:
            topics=detect_topics(s["message"])
            if topics:
                fields["topics"]=topics
            elif s["message"].strip() and not reply:
                # Do not answer an unrelated new question using stale context.
                fields["topics"]=[]
        return {"fields":fields}
    def finish(s,answer):
        return {"result":answer,"turn":s["requested_turn"]+1}
    graph=StateGraph(State)
    graph.add_node("prepare",prepare)
    graph.add_node("government",lambda s:finish(s,government_answer(s["fields"])))
    graph.add_node("jobs",lambda s:finish(s,job_match(s["fields"])))
    graph.add_edge(START,"prepare")
    graph.add_conditional_edges("prepare",lambda s:s["app"],{"government":"government","jobs":"jobs"})
    graph.add_edge("government",END)
    graph.add_edge("jobs",END)
    return graph.compile(checkpointer=saver)

class ProjectService:
    def __init__(self,path):
        self.path=Path(path)
        self.path.mkdir(parents=True,exist_ok=True)
        self.registry=self.path/"registry.sqlite"
        self.checkpoints=self.path/"checkpoints.sqlite"
        self.lock=RLock()  # one app instance / one worker only
        with self._connect() as con:
            con.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, tenant TEXT NOT NULL, user TEXT NOT NULL, app TEXT NOT NULL, initial TEXT NOT NULL)")
            con.execute("CREATE TABLE IF NOT EXISTS job_preferences (tenant TEXT NOT NULL, user TEXT NOT NULL, profile TEXT NOT NULL, PRIMARY KEY(tenant,user))")

    @contextmanager
    def _connect(self):
        con=sqlite3.connect(self.registry,timeout=10)
        try:
            with con:
                yield con
        finally:
            con.close()

    def _owned(self,ident,sid):
        with self._connect() as con:
            row=con.execute("SELECT app, initial FROM sessions WHERE id=? AND tenant=? AND user=?",(sid,ident.tenant,ident.user)).fetchone()
        if row is None: raise SessionNotFound("session not found")
        return row[0],json.loads(row[1])

    def preferences(self,ident):
        with self.lock,self._connect() as con:
            row=con.execute("SELECT profile FROM job_preferences WHERE tenant=? AND user=?",(ident.tenant,ident.user)).fetchone()
            return json.loads(row[0]) if row else {}

    def put_preferences(self,ident,fields):
        fields=validate_fields("jobs",fields)
        with self.lock,self._connect() as con:
            con.execute("INSERT INTO job_preferences VALUES(?,?,?) ON CONFLICT(tenant,user) DO UPDATE SET profile=excluded.profile",(ident.tenant,ident.user,json.dumps(fields,ensure_ascii=False)))
        return fields

    def delete_preferences(self,ident):
        with self.lock,self._connect() as con:
            con.execute("DELETE FROM job_preferences WHERE tenant=? AND user=?",(ident.tenant,ident.user))

    def create_session(self,ident,app,use_saved_profile=False):
        if app not in ("government","jobs"): raise ValueError("invalid project")
        if use_saved_profile and app!="jobs": raise ValueError("saved job profile only applies to jobs")
        with self.lock:
            initial=self.preferences(ident) if use_saved_profile else {}
            sid=uuid4().hex
            with self._connect() as con:
                con.execute("INSERT INTO sessions VALUES(?,?,?,?,?)",(sid,ident.tenant,ident.user,app,json.dumps(initial,ensure_ascii=False)))
        return {"session_id":sid,"app":app,"turn":0,"fields":initial,"result":None}

    def _view(self,graph,cfg,sid,app,initial):
        state=graph.get_state(cfg)
        s=state.values or {}
        if state.next:
            raise TurnConflict("unfinished checkpoint; inspect via isolated lab, start a new session")
        return {"session_id":sid,"app":app,"turn":s.get("turn",0),"fields":s.get("fields",initial),"result":s.get("result")}

    def session(self,ident,sid):
        with self.lock:
            app,initial=self._owned(ident,sid)
            with SqliteSaver.from_conn_string(str(self.checkpoints)) as saver:
                graph=project_graph(saver);cfg={"configurable":{"thread_id":sid}}
                return self._view(graph,cfg,sid,app,initial)

    def turn(self,ident,sid,expected_turn,message,fields):
        if type(expected_turn) is not int or expected_turn<0: raise ValueError("invalid revision")
        if not isinstance(message,str) or len(message)>2000: raise ValueError("message too long or invalid")
        with self.lock:
            app,initial=self._owned(ident,sid)
            updates=validate_fields(app,fields)
            if not message.strip() and not updates: raise ValueError("empty turn")
            with SqliteSaver.from_conn_string(str(self.checkpoints)) as saver:
                graph=project_graph(saver);cfg={"configurable":{"thread_id":sid}}
                current=self._view(graph,cfg,sid,app,initial)
                if expected_turn!=current["turn"]: raise TurnConflict("stale revision; GET session before retry")
                result=graph.invoke({"app":app,"initial":initial,"requested_turn":expected_turn,
                                     "message":message,"updates":updates},cfg)
                return {"session_id":sid,"app":app,"turn":result["turn"],"fields":result["fields"],"result":result["result"]}
