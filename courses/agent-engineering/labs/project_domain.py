"""Synthetic capstone decision contracts: deterministic, not real policy/jobs."""
import json
from datetime import date
from pathlib import Path
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field
from .capstones import WEIGHTS, match_score

FIXTURES=Path(__file__).resolve().parents[1]/"fixtures"
TEACHING_DATE="2026-12-19"
TOPICS=("居住证","社保","企业登记","公积金")
CITIES=("示例市","演示市")
DEGREES=("大专","本科","硕士")
ROLES=("SRE","AI Infra","DevOps")
Text=Annotated[str,Field(min_length=1,max_length=80)]
Items=Annotated[list[Text],Field(max_length=30)]

class GovernmentFields(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    region: Text | None=None
    as_of: date | None=None
    topics: Annotated[list[Literal["居住证","社保","企业登记","公积金"]],Field(max_length=4)] | None=None

class JobFields(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    role: Literal["SRE","AI Infra","DevOps"] | None=None
    city: Text | None=None
    degree: Literal["大专","本科","硕士"] | None=None
    years: Annotated[int,Field(strict=True,ge=0,le=60)] | None=None
    skills: Items | None=None
    duties: Items | None=None
    certs: Items | None=None
    min_salary: Annotated[int,Field(strict=True,ge=1,le=100)] | None=None

def validate_fields(app,fields):
    model=GovernmentFields if app=="government" else JobFields
    return model.model_validate(fields).model_dump(mode="json",exclude_unset=True)

def detect_topics(message):
    return [topic for topic in TOPICS if topic in message]

def parse_reply(app,message):
    """Only exact, unambiguous slot replies; no inference about qualifications."""
    msg=message.strip()
    if app=="government":
        if msg in CITIES: return {"region":msg}
        return {}
    if msg in ROLES: return {"role":msg}
    if msg in CITIES: return {"city":msg}
    if msg in DEGREES: return {"degree":msg}
    if msg.endswith("年") and msg[:-1].isascii() and msg[:-1].isdigit() and len(msg[:-1])<=2:
        years=int(msg[:-1])
        if years<=60: return {"years":years}
    return {}

def government_answer(fields):
    region=fields.get("region")
    topics=list(dict.fromkeys(fields.get("topics") or []))
    as_of=fields.get("as_of") or TEACHING_DATE
    answer={"synthetic":True,"as_of":as_of,"citations":[]}
    missing=[k for k,v in (("region",region),("topic",topics)) if not v]
    if missing:
        return {**answer,"status":"clarify","missing":missing,
                "answer":"请补充"+("、".join("办理地区" if k=="region" else "办理事项" for k in missing))+"。本课程仅使用虚构示例资料。"}
    when=date.fromisoformat(as_of)
    policies=json.loads((FIXTURES/"government_policies.json").read_text())
    unavailable=[]
    for topic in topics:
        eligible=[p for p in policies if p["region"]==region and p["topic"]==topic and date.fromisoformat(p["valid_from"])<=when<=date.fromisoformat(p["valid_until"])]
        if len(eligible)!=1:
            unavailable.append(topic)
            continue
        policy=eligible[0]
        answer["citations"].append({
            **policy,"source":"fixtures/government_policies.json#"+policy["id"]
        })
    if not answer["citations"]:
        return {**answer,"status":"no_evidence","unavailable_topics":unavailable,
                "answer":"无匹配的合成辖区、事项或有效版本。请向真实当地主管部门核实，不提供真实办理结论。"}
    fragments=[f'{p["topic"]}：示例材料为{"、".join(p["materials"])}；示例流程为{" → ".join(p["steps"])}。[{p["id"]}]' for p in answer["citations"]]
    if unavailable: fragments.append("以下事项证据不足："+ "、".join(unavailable)+"，需人工确认。")
    return {**answer,"status":"partial" if unavailable else "answered","unavailable_topics":unavailable,
            "answer":"仅教学合成资料，非真实政策。"+" ".join(fragments)}

def overlap(actual,desired):
    a={str(x).strip().casefold() for x in (actual or [])}
    d={str(x).strip().casefold() for x in desired}
    return 100*len(a & d)/len(d) if d else 100

def job_match(profile):
    required=("role","city","degree","years","skills")
    missing=[k for k in required if profile.get(k) is None or profile[k]==""]
    if missing:
        labels={"role":"岗位","city":"城市","degree":"学历","years":"工作年限","skills":"已有技能"}
        return {"synthetic":True,"status":"clarify","missing":missing,"jobs":[],
                "answer":"请补充"+ "、".join(labels[k] for k in missing)+"。"}
    rows=json.loads((FIXTURES/"jobs.json").read_text())
    results=[];excluded=[]
    target=profile.get("min_salary")
    for j in rows:
        reasons=[]
        if j["role"]!=profile["role"]: reasons.append("role")
        if j["city"]!=profile["city"]: reasons.append("city")
        if profile["degree"] not in j["degrees"]: reasons.append("degree")
        if profile["years"]<j["min_years"]: reasons.append("years")
        if target is not None and target>j["salary_max"]: reasons.append("salary")
        if reasons:
            excluded.append({"id":j["id"],"reasons":reasons})
            continue
        dims={"skills":overlap(profile["skills"],j["skills"]),
              "experience":min(100,100*profile["years"]/j["preferred_years"]),
              "duties":overlap(profile.get("duties"),j["duties"]),
              "credentials":overlap(profile.get("certs"),j["certs"]),
              "preferences":50 if target is None else (100 if j["salary_min"]>=target else 60)}
        known={k.casefold() for k in profile["skills"]}
        gap=[k for k in j["skills"] if k.casefold() not in known]
        results.append({"id":j["id"],"title":j["title"],"score":round(match_score(dims),2),
                        "dimensions":{k:round(v,6) for k,v in dims.items()},"weights":dict(WEIGHTS),
                        "salary_k_month":[j["salary_min"],j["salary_max"]],"gap":gap,
                        "suggestions":[f"练习 {s} 并提交实验与排障证据" for s in gap],
                        "source":"fixtures/jobs.json#"+j["id"]})
    results.sort(key=lambda x:(-x["score"],x["id"]))
    return {"synthetic":True,"status":"matched" if results else "no_match","jobs":results,"excluded":excluded,
            "answer":"仅合成教学岗位；匹配分不是录用概率。"+ ("已按软指标排名，硬门槛已独立过滤。" if results else "没有满足硬性条件的合成职位。")}
