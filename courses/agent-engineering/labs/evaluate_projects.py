"""Fixed synthetic case evaluation: policy coverage/validity and job matching."""
import json
from .project_domain import FIXTURES, government_answer, job_match

def evaluate_projects():
    results=[]
    for name,fn,expected in (("government",government_answer,"citations"),("jobs",job_match,"jobs")):
        cases=json.loads((FIXTURES/(name+"_eval.json")).read_text())
        if not cases or len({c["id"] for c in cases})!=len(cases): raise ValueError("case IDs must be unique")
        for c in cases:
            result=fn(c["fields"])
            actual=[x["id"] for x in result[expected]]
            results.append({"project":name,"id":c["id"],"pass":result["status"]==c["status"] and actual==c[expected]})
    summary={}
    for name in ("government","jobs"):
        rows=[r for r in results if r["project"]==name]
        summary[name]={"passed":sum(r["pass"] for r in rows),"total":len(rows)}
    return {"scope":"fixed synthetic cases (not real policy, recruitment, or model eval)","summary":summary,"results":results}

if __name__=="__main__":
    report=evaluate_projects()
    print(json.dumps(report,indent=2,ensure_ascii=False))
    raise SystemExit(0 if all(r["pass"] for r in report["results"]) else 1)
