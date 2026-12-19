"""Independent acceptance for real incident replay, including security boundaries."""
import json
import unittest
from labs.incidents import replay

class IncidentTests(unittest.TestCase):
    def check_pair(self, lesson, failed, recovered):
        before=replay(lesson,"incident")
        after=replay(lesson,"recovery")
        for key,value in failed.items():
            self.assertEqual(before["evidence"][key],value, (lesson,key,before))
        for key,value in recovered.items():
            self.assertEqual(after["evidence"][key],value, (lesson,key,after))
        self.assertNotEqual(before["evidence"],after["evidence"])
        # The reports are fixture-only, JSON serializable and reproducible.
        self.assertEqual(before,replay(lesson,"incident"))
        self.assertEqual(after,replay(lesson,"recovery"))
        json.dumps(before,ensure_ascii=False)
        json.dumps(after,ensure_ascii=False)

    def test_01_parallel_reducer(self):
        self.check_pair("01",{"exception":"InvalidUpdateError","finished":False},
                        {"exception":None,"value":3,"finished":True})

    def test_02_http_authentication(self):
        self.check_pair("02",{"http_status":403,"error":"HTTP 403","evidence_count":0},
                        {"http_status":200,"error":None,"evidence_count":1})

    def test_03_model_citations(self):
        self.check_pair("03",{"status":"rejected","supplied_ids":["doc-1"],"returned_ids":["unknown"]},
                        {"status":"accepted","supplied_ids":["doc-1"],"returned_ids":["doc-1"]})

    def test_04_empty_retrieval(self):
        self.check_pair("04",{"status":"no_evidence","search_calls":1,"model_calls":0,"evidence_count":0},
                        {"status":"answered","search_calls":1,"model_calls":1,"evidence_count":1})

    def test_05_scope(self):
        self.check_pair("05",{"status":"denied","searched_kbs":[],"authorized":["hr"]},
                        {"status":"answered","searched_kbs":[["hr"]],"authorized":["hr"]})

    def test_06_tool_allowlist(self):
        self.check_pair("06",{"status":"rejected","tool_messages":[],"attempted_tool":"unregistered","final":None},
                        {"status":"answered","tool_messages":["5"],"attempted_tool":"add_numbers","final":"5"})

    def test_07_memory_scope(self):
        self.check_pair("07",{"history":["new"],"original_history":["first"],"same_thread":False},
                        {"history":["first","new"],"original_history":["first","new"],"same_thread":True})

    def test_08_retry_budget(self):
        self.check_pair("08",{"status":"no_evidence","attempts":2,"quality_checks":[False,False],"distinct_queries":2},
                        {"status":"answered","attempts":2,"quality_checks":[False,True],"distinct_queries":2})

    def test_09_human_approval(self):
        self.check_pair("09",{"paused":True,"before_tickets":0,"decision":"rejected","after_tickets":0,"status":"rejected"},
                        {"paused":True,"before_tickets":0,"decision":"approved","after_tickets":1,"status":"executed"})

    def test_10_supervisor_quality(self):
        self.check_pair("10",{"report":"NOT_VERIFIED","attempts":2,"evidence_count":0},
                        {"report":"教学证据","attempts":2,"evidence_count":1})

    def test_11_policy_scope(self):
        self.check_pair("11",{"first_status":"clarify","first_missing":["region"],"status":"clarify","citation_ids":[],"expired_status":"no_evidence"},
                        {"first_status":"clarify","first_missing":["region"],"status":"answered","citation_ids":["gov-demo-residence-2026"],"expired_status":"no_evidence"})

    def test_12_stale_revision(self):
        self.check_pair("12",{"status":"conflict","turn_before":1,"turn_after":1,"min_salary":None,"matched_ids":["job-sre-a"],"excluded_sre_b":["degree"]},
                        {"status":"matched","turn_before":1,"turn_after":2,"min_salary":15,"matched_ids":["job-sre-a"],"excluded_sre_b":["degree"]})
