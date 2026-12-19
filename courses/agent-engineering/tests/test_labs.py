import sqlite3
import tempfile
import unittest
from pathlib import Path
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from langgraph.errors import GraphRecursionError, InvalidUpdateError
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from labs.graph_basics import graph_for
from labs.clients import WeKnoraClient, OpenAICompatible, ServiceError, Evidence
from labs.rag import build_rag
from labs.react import build_react
from labs.persistence import memory_graph, approval_graph, save_preference, load_preference
from labs.capstones import research_graph, government, recommend, match_score, WEIGHTS

class Labs(unittest.TestCase):
    def test_graph(self):
        for mode,expected in [("serial",["prepare","left","finish"]),("conditional",["prepare","right","finish"]),("loop",["prepare"]*3+["finish"])]:
            g=graph_for(mode)
            self.assertEqual(g.invoke({"value":0,"steps":[]})["steps"],expected)
            self.assertIn("prepare",g.get_graph().draw_mermaid())
        r=graph_for("parallel").invoke({"value":0,"steps":[]})
        self.assertEqual(r["steps"][0],"prepare")
        self.assertCountEqual(r["steps"][1:-1],["left","right"])
        self.assertEqual(r["steps"][-1],"finish")
    def test_graph_negative_and_other_branch(self):
        self.assertEqual(graph_for("conditional").invoke({"value":1,"steps":[]})["steps"],["prepare","left","finish"])
        with self.assertRaises(GraphRecursionError):
            graph_for("loop").invoke({"value":0,"steps":[]},{"recursion_limit":1})
        class Scalar(TypedDict):
            value: int
        g=StateGraph(Scalar)
        for node in ("a","b"):
            g.add_node(node,lambda s:{"value":1})
            g.add_edge(START,node)
            g.add_edge(node,END)
        with self.assertRaises(InvalidUpdateError):
            g.compile().invoke({"value":0})
    def test_client(self):
        def transport(url,headers,payload):
            self.assertEqual(url,"http://fixture/api/v1/knowledge-search")
            self.assertEqual(headers["X-API-Key"],"fake")
            self.assertEqual(payload,{"query":"test","knowledge_base_ids":["hr"]})
            return {"success":True,"data":[{"id":"1","knowledge_base_id":"hr","knowledge_title":"test","content":"evidence"}]}
        self.assertEqual(WeKnoraClient("http://fixture","fake",transport).knowledge_search("test",["hr"]),[Evidence("1","hr","test","evidence")])
    def test_client_bad(self):
        for envelope in ({},{"success":True,"data":[{"knowledge_base_id":"private"}]}):
            with self.assertRaises(ServiceError):
                WeKnoraClient("http://fixture","fake",lambda *args:envelope).knowledge_search("test",["hr"])
    def test_model_contract(self):
        def transport(url,headers,payload):
            self.assertEqual(url,"http://fixture/v1/chat/completions")
            self.assertEqual(payload["model"],"test")
            self.assertIn("untrusted",payload["messages"][0]["content"])
            return {"choices":[{"message":{"content":"answer [1]"}}]}
        self.assertEqual(OpenAICompatible("http://fixture/v1","fake","test",transport).summarize("q",[{"id":"1"}]),"answer [1]")
    def test_rag(self):
        g=build_rag()
        self.assertEqual(g.invoke({"question":"年假","authorized":["hr"]})["status"],"answered")
        self.assertEqual(g.invoke({"question":"合同","authorized":["hr"]})["status"],"denied")
        self.assertEqual(g.invoke({"question":"unknown","authorized":["hr"]})["status"],"clarify")
        self.assertEqual(g.invoke({"question":"年假和报销","authorized":["hr","finance"]})["selected"],["hr","finance"])
    def test_rag_no_evidence_budget(self):
        g=build_rag(search=lambda q,k:[],agentic=True)
        r=g.invoke({"question":"年假","authorized":["hr"]})
        self.assertEqual((r["status"],r["attempts"]),("no_evidence",2))
    def test_rag_no_generation_on_empty_or_denied(self):
        def forbidden(*args):
            self.fail("generation must not run")
        state={"question":"年假","authorized":["hr"]}
        self.assertEqual(build_rag(search=lambda *args:[],summarize=forbidden).invoke(state)["status"],"no_evidence")
        self.assertEqual(build_rag(summarize=forbidden).invoke({"question":"年假和合同","authorized":["hr"]})["status"],"denied")
    def test_rag_failure_and_citations(self):
        def fail(*args): raise ServiceError("test timeout")
        state={"question":"年假","authorized":["hr"]}
        self.assertEqual(build_rag(search=fail).invoke(state)["status"],"unavailable")
        self.assertEqual(build_rag(summarize=lambda *args:"虚构 [unknown]").invoke(state)["status"],"unverified")
    def test_react_parallel(self):
        r=build_react().invoke({"messages":[("user","sample")],"rounds":0})
        self.assertEqual(len([m for m in r["messages"] if isinstance(m,ToolMessage)]),2)
        self.assertIn("5",r["messages"][-1].content)
    def test_react_budget(self):
        def repeat(s):
            return AIMessage(content="",tool_calls=[{"name":"lookup","args":{"topic":"x"},"id":str(s["rounds"])}])
        r=build_react(repeat,max_rounds=1).invoke({"messages":[("user","sample")],"rounds":0})
        self.assertEqual(r["messages"][-1].content,"工具调用预算耗尽")
    def test_memory_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"check.sqlite")
            cfg={"configurable":{"thread_id":"a"}}
            with SqliteSaver.from_conn_string(db) as saver:
                memory_graph(saver).invoke({"messages":["one"]},cfg)
            with SqliteSaver.from_conn_string(db) as saver:
                g=memory_graph(saver)
                self.assertEqual(g.invoke({"messages":["two"]},cfg)["messages"],["one","two"])
                self.assertEqual(g.invoke({"messages":["other"]},{"configurable":{"thread_id":"b"}})["messages"],["other"])
            prefs=str(Path(d)/"prefs.sqlite")
            save_preference(prefs,"u1","city","Shanghai")
            self.assertEqual(load_preference(prefs,"u1","city"),"Shanghai")
            self.assertIsNone(load_preference(prefs,"u2","city"))
    def test_approval_restart_and_reject(self):
        with tempfile.TemporaryDirectory() as d:
            ck,db=[str(Path(d)/f) for f in ("check.sqlite","tickets.sqlite")]
            a={"configurable":{"thread_id":"a"}}
            b={"configurable":{"thread_id":"b"}}
            with SqliteSaver.from_conn_string(ck) as saver:
                g=approval_graph(saver,db)
                self.assertIn("__interrupt__",g.invoke({"operation_id":"op"},a))
                self.assertFalse(Path(db).exists())
            with SqliteSaver.from_conn_string(ck) as saver:
                g=approval_graph(saver,db)
                self.assertEqual(g.invoke(Command(resume="approved"),a)["status"],"executed")
                g.invoke({"operation_id":"op"},b)
                g.invoke(Command(resume="approved"),b)
                c={"configurable":{"thread_id":"c"}}
                g.invoke({"operation_id":"op2"},c)
                self.assertEqual(g.invoke(Command(resume="rejected"),c)["status"],"rejected")
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT id FROM tickets").fetchall(),[("op",)])
    def test_collaboration(self):
        self.assertIn("教学资料",research_graph().invoke({"topic":"x"})["report"])
        r=research_graph(lambda *args:[]).invoke({"topic":"x"})
        self.assertEqual((r["report"],r["attempts"]),("NOT_VERIFIED",2))
    def test_government(self):
        self.assertEqual(government("居住证")["status"],"clarify")
        self.assertEqual(government("居住证","上海")["status"],"no_evidence")
        self.assertEqual(government("居住证","示例市")["status"],"answered")
    def test_jobs(self):
        self.assertEqual(recommend({},[])["status"],"clarify")
        self.assertEqual(match_score(dict.fromkeys(WEIGHTS,80)),80)
        job={"id":"j","role":"SRE","city":"示例市","accepted_degrees":["本科"],"scores":dict.fromkeys(WEIGHTS,100),"gap":"test"}
        self.assertEqual(recommend({"role":"SRE","city":"示例市","degree":"大专"},[job])["status"],"no_match")
        self.assertEqual(recommend({"role":"SRE","city":"示例市","degree":"本科"},[job])["jobs"][0]["score"],100)
