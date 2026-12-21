"""Opt-in disposable PostgreSQL checkpoint and Store lesson.

Trust is provided by the test caller; scope keys are not an authentication layer.
Only connects with explicit --allow-test-db and DSN database agent_lab.
"""
import argparse
import hashlib
import json
import os
from urllib.parse import urlsplit
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
from langgraph.types import Command
from .persistence import memory_graph, approval_graph

def test_dsn(dsn):
    uri=urlsplit(dsn)
    if uri.scheme not in ("postgresql","postgres") or uri.path!="/agent_lab":
        raise ValueError("disposable agent_lab database required")
    return dsn

def scoped_thread(tenant,user,thread,purpose):
    if not all(isinstance(x,str) and x.strip() for x in (tenant,user,thread,purpose)):
        raise ValueError("scope components required")
    return hashlib.sha256(json.dumps([tenant,user,thread,purpose],ensure_ascii=False).encode()).hexdigest()

def namespace(tenant,user):
    if not tenant or not user:
        raise ValueError("tenant and user required")
    return ("agent-lab",tenant,user)

def invoke(dsn,mode,tenant,user,thread,value,*,tickets=None):
    dsn=test_dsn(dsn)
    cfg={"configurable":{"thread_id":scoped_thread(tenant,user,thread,mode if mode=="memory" else "approval")}}
    ns=namespace(tenant,user)
    with PostgresSaver.from_conn_string(dsn) as saver, PostgresStore.from_conn_string(dsn) as store:
        if mode=="init":
            saver.setup()
            store.setup()
            return {"status":"initialized"}
        if mode=="memory":
            result=memory_graph(saver).invoke({"messages":[value]},cfg)
            pref=store.get(ns,"preference")
            return {"messages":result["messages"],"preference":pref.value["value"] if pref else None}
        if mode=="remember":
            store.put(ns,"preference",{"value":value})
            return {"status":"stored"}
        if mode=="forget":
            store.delete(ns,"preference")
            return {"status":"deleted"}
        if not tickets: raise ValueError("local synthetic ticket DB path required")
        graph=approval_graph(saver,tickets)
        if mode=="approval":
            result=graph.invoke({"operation_id":scoped_thread(tenant,user,thread,"operation")},cfg)
        elif mode=="resume":
            if value not in ("approved","rejected"): raise ValueError("invalid decision")
            result=graph.invoke(Command(resume=value),cfg)
        else:
            raise ValueError("unknown mode")
        return {"status":"waiting" if "__interrupt__" in result else result.get("status")}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["init","memory","remember","forget","approval","resume"])
    p.add_argument("--allow-test-db",action="store_true")
    p.add_argument("--tenant",default="fixture")
    p.add_argument("--user",default="fixture")
    p.add_argument("--thread",default="fixture")
    p.add_argument("--value",default="synthetic")
    p.add_argument("--tickets")
    args=p.parse_args(argv)
    if not args.allow_test_db: p.error("explicit --allow-test-db required")
    try: dsn=test_dsn(os.environ["AGENT_LAB_PG_DSN"])
    except (ValueError,KeyError): p.error("AGENT_LAB_PG_DSN must target the disposable agent_lab database")
    print(json.dumps(invoke(dsn,args.mode,args.tenant,args.user,args.thread,args.value,tickets=args.tickets),ensure_ascii=False))

if __name__=="__main__":
    main()
