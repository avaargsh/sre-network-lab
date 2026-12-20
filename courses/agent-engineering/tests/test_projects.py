import json
import tempfile
import unittest
from pathlib import Path
from labs.project_domain import government_answer, job_match
from labs.project_service import ProjectService, Identity, SessionNotFound, TurnConflict

class Projects(unittest.TestCase):
    def test_gov_active_and_expired(self):
        r=government_answer({"region":"示例市","as_of":"2026-12-19","topics":["居住证"]})
        self.assertEqual(r["status"],"answered")
        self.assertEqual([x["id"] for x in r["citations"]],["gov-demo-residence-2026"])
        self.assertEqual(government_answer({"region":"示例市","as_of":"2027-01-01","topics":["居住证"]})["status"],"no_evidence")
        self.assertEqual(government_answer({"region":"示例市","as_of":"2026-12-19","topics":["居住证","公积金"]})["status"],"partial")
        self.assertEqual(government_answer({"region":"上海","topics":["居住证"]})["status"],"no_evidence")
    def test_jobs_hard_filter_score(self):
        profile={"role":"SRE","city":"示例市","degree":"大专","years":4,"skills":["Linux","Kubernetes"],"duties":["排障"],"certs":["CKA"],"min_salary":15}
        r=job_match(profile)
        self.assertEqual([x["id"] for x in r["jobs"]],["job-sre-a"])
        m=r["jobs"][0]
        self.assertAlmostEqual(m["score"],74.33,places=2)
        self.assertEqual(m["gap"],["Prometheus"])
        self.assertEqual(job_match(dict(profile,min_salary=30))["status"],"no_match")
        self.assertEqual(job_match(dict(profile,skills=None))["missing"],["skills"])
    def test_sessions_and_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Identity("demo","a"),Identity("demo","b")
            service=ProjectService(Path(d))
            sid=service.create_session(a,"government")["session_id"]
            r=service.turn(a,sid,0,"居住证怎么办",{})
            self.assertEqual((r["turn"],r["result"]["status"]),(1,"clarify"))
            # New process/service instance reopens persisted state.
            service=ProjectService(Path(d))
            r=service.turn(a,sid,1,"示例市",{})
            self.assertEqual((r["turn"],r["result"]["status"]),(2,"answered"))
            self.assertEqual(service.session(a,sid)["result"]["citations"][0]["id"],"gov-demo-residence-2026")
            with self.assertRaises(SessionNotFound): service.session(b,sid)
            with self.assertRaises(TurnConflict): service.turn(a,sid,1,"示例市",{})
            service.put_preferences(a,{"role":"SRE","city":"示例市","degree":"大专","years":4,"skills":["Linux"]})
            service2=ProjectService(Path(d))
            self.assertEqual(service2.preferences(a)["role"],"SRE")
            self.assertEqual(service2.preferences(b),{})
            t=service2.create_session(a,"jobs",True)["session_id"]
            self.assertEqual(service2.turn(a,t,0,"推荐",{})["result"]["status"],"matched")
            x=service2.create_session(a,"jobs",False)["session_id"]
            self.assertEqual(service2.turn(a,x,0,"推荐",{})["result"]["status"],"clarify")
            service2.delete_preferences(a)
            self.assertEqual(service2.preferences(a),{})
    def test_unknown_question_not_reusing_stale_topic(self):
        with tempfile.TemporaryDirectory() as d:
            s=ProjectService(Path(d)); a=Identity("demo","a")
            sid=s.create_session(a,"government")["session_id"]
            s.turn(a,sid,0,"居住证",{"region":"示例市"})
            result=s.turn(a,sid,1,"申请护照",{})["result"]
            self.assertEqual(result["status"],"clarify")
            self.assertEqual(result["citations"],[])
    def test_fixed_project_dataset(self):
        from labs.evaluate_projects import evaluate_projects
        r=evaluate_projects()
        self.assertEqual(r["summary"],{"government":{"passed":50,"total":50},"jobs":{"passed":30,"total":30}})
    def test_scores_recompute_and_hard_gate(self):
        from labs.project_domain import FIXTURES
        for case in json.loads((FIXTURES/"jobs_eval.json").read_text()):
            result=job_match(case["fields"])
            for job in result["jobs"]:
                calculated=sum(job["dimensions"][k]*w/100 for k,w in job["weights"].items())
                self.assertAlmostEqual(job["score"],calculated,delta=.0051)
                self.assertGreaterEqual(job["score"],0)
                self.assertLessEqual(job["score"],100)
    def test_unknown_question_with_region_patch_is_not_old_topic(self):
        with tempfile.TemporaryDirectory() as d:
            s=ProjectService(Path(d)); a=Identity("demo","a")
            sid=s.create_session(a,"government")["session_id"]
            s.turn(a,sid,0,"居住证",{"region":"示例市"})
            r=s.turn(a,sid,1,"申请护照",{"region":"演示市"})["result"]
            self.assertEqual(r["status"],"clarify")
            self.assertEqual(r["citations"],[])
