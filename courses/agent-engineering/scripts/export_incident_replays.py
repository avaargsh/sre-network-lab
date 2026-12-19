"""Export deterministic, redacted synthetic incident observations for the static site."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from labs.incidents import CASES,replay

def snapshot():
    return {"schema":1,"boundary":"synthetic local incident replay; not browser execution",
            "lessons":{lesson:{stage:replay(lesson,stage) for stage in ("incident","recovery")}
                        for lesson in CASES}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    path=ROOT/"fixtures"/"incident-replays.json"
    result=json.dumps(snapshot(),ensure_ascii=False,indent=2)+"\n"
    if args.check:
        if path.read_text(encoding="utf-8")!=result:
            raise SystemExit("Incident replay snapshot changed; inspect actual evidence before regenerating")
        print("12 lessons / 24 synthetic observations match actual replay")
    else:
        path.write_text(result,encoding="utf-8")

if __name__=="__main__":
    main()
