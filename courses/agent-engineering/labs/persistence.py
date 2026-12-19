"""Lessons 07/09: real SQLite checkpoint, durable resume, local-only effect."""
import sqlite3
from operator import add
from typing import Annotated, TypedDict
from langgraph.graph import START, END, StateGraph
from langgraph.types import Command, interrupt

class Memory(TypedDict):
    messages: Annotated[list[str], add]

def memory_graph(saver):
    g=StateGraph(Memory)
    g.add_node("record",lambda s:{"messages":[]})
    g.add_edge(START,"record")
    g.add_edge("record",END)
    return g.compile(checkpointer=saver)

def save_preference(db, user, key, value):
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS prefs(user TEXT, key TEXT, value TEXT, PRIMARY KEY(user,key))")
        conn.execute("INSERT INTO prefs VALUES(?,?,?) ON CONFLICT(user,key) DO UPDATE SET value=excluded.value",(user,key,value))

def load_preference(db, user, key):
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS prefs(user TEXT, key TEXT, value TEXT, PRIMARY KEY(user,key))")
        row=conn.execute("SELECT value FROM prefs WHERE user=? AND key=?",(user,key)).fetchone()
        return row[0] if row else None

class Approval(TypedDict, total=False):
    operation_id: str
    decision: str
    status: str

def approval_graph(saver, db):
    def approve(s):
        decision=interrupt({"operation_id":s["operation_id"],"action":"write synthetic IT ticket","options":["approved","rejected"]})
        if decision not in ("approved","rejected"):
            raise ValueError("invalid approval")
        return {"decision":decision}
    def execute(s):
        # Only writes a synthetic local ticket; unique key prevents replay duplication.
        with sqlite3.connect(db) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY)")
            conn.execute("INSERT OR IGNORE INTO tickets VALUES(?)",(s["operation_id"],))
        return {"status":"executed"}
    g=StateGraph(Approval)
    g.add_node("approve",approve)
    g.add_node("execute",execute)
    g.add_node("reject",lambda s:{"status":"rejected"})
    g.add_edge(START,"approve")
    g.add_conditional_edges("approve",lambda s:s["decision"],{"approved":"execute","rejected":"reject"})
    g.add_edge("execute",END)
    g.add_edge("reject",END)
    return g.compile(checkpointer=saver)

if __name__=="__main__":
    from langgraph.checkpoint.sqlite import SqliteSaver
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["memory","approval"])
    p.add_argument("--thread",required=True)
    p.add_argument("--resume",choices=["approved","rejected"])
    p.add_argument("--message",default="合成消息")
    a=p.parse_args()
    config={"configurable":{"thread_id":a.thread}}
    with SqliteSaver.from_conn_string("checkpoints.sqlite") as saver:
        if a.mode=="memory":
            print(memory_graph(saver).invoke({"messages":[a.message]},config))
        else:
            g=approval_graph(saver,"tickets.sqlite")
            print(g.invoke(Command(resume=a.resume) if a.resume else {"operation_id":a.thread},config))
