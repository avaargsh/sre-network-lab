import json
import unittest
from labs.evaluate import evaluate, CASES
from labs.rag import build_rag, fixture_search

class Evaluation(unittest.TestCase):
    def test_fixed_dataset(self):
        cases=json.loads(CASES.read_text())
        self.assertEqual(len(cases),24)
        self.assertEqual(len({x["id"] for x in cases}),24)
        result=evaluate(cases)
        self.assertEqual((result["passed"],result["total"]),(48,48))
        for mode,attempts in [("classic",1),("agentic",2)]:
            empty=next(r for r in result["results"] if r["id"]=="empty-01" and r["mode"]==mode)
            self.assertEqual(empty["attempts"],attempts)
    def test_grade_and_rewrite(self):
        def fetch(query,allowed):
            if query=="年假": return []
            self.assertEqual(allowed,["hr"])
            return fixture_search(query,allowed)
        result=build_rag(fetch,agentic=True,rewrite_query=lambda q,n:q+" 审批",grade=lambda q,e: bool(e)).invoke({"question":"年假","authorized":["hr"]})
        self.assertEqual((result["status"],result["attempts"]),("answered",2))
        reject=build_rag(agentic=True,grade=lambda q,e:False).invoke({"question":"年假","authorized":["hr"]})
        self.assertEqual((reject["status"],reject["attempts"]),("no_evidence",2))
