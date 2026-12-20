"""Public formative checks. CLI exits nonzero on any failing check."""
import argparse
import copy
import importlib
from .tasks import TASKS

def check_task(task, module):
    fn=getattr(module,task.function)
    results=[]
    for case in task.cases:
        args=copy.deepcopy(case.args)
        try:
            actual=fn(*args)
            unchanged=args==case.args
            ok=type(actual) is type(case.expected) and actual==case.expected and unchanged
            detail=f"expected={case.expected!r}, actual={actual!r}" if unchanged else "输入参数被改变；请返回新值"
        except Exception as exc:
            ok=False
            detail=f"{type(exc).__name__}: {exc}"
        results.append((case,ok,detail))
    return results

def main():
    p=argparse.ArgumentParser(description="按课检查学习练习")
    p.add_argument("--lesson",choices=[t.lesson for t in TASKS]+["all"],default="all")
    p.add_argument("--reference",action="store_true",help="验证参考答案，不代表学生通过")
    a=p.parse_args()
    module=importlib.import_module("practice.reference" if a.reference else "practice.student")
    total=passed=0
    for task in TASKS:
        if a.lesson not in ("all",task.lesson): continue
        print(f"\n第 {task.lesson} 课 | {task.function} | {task.goal}")
        for case,ok,detail in check_task(task,module):
            total+=1; passed+=ok
            print(f"  {'PASS' if ok else 'FAIL'} {case.name}")
            if not ok: print(f"    {detail}\n    提示：{case.hint}")
    print(f"\n{'参考答案' if a.reference else '学生代码'}：{passed}/{total}；公开形成性测试，不等于掌握度。")
    return 0 if passed==total else 1

if __name__=="__main__":
    raise SystemExit(main())
