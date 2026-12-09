"""Synthetic one-feature ridge regression, standard library only."""
import json
import math
from statistics import mean

TRAIN=[(0,1),(1,3),(2,5),(3,7),(4,10),(5,11),(6,13),(7,15)]
VALIDATION=[(8,17),(9,19),(10,21)]
TEST=[(11,23),(12,25),(13,27)]
LAMBDAS=(0,0.1,1)

def check_rows(rows):
    if not rows or any(not math.isfinite(x) or not math.isfinite(y) for x,y in rows):
        raise ValueError("finite nonempty samples required")

def fit(rows,lam):
    check_rows(rows)
    if not math.isfinite(lam) or lam<0:
        raise ValueError("lambda must be finite and nonnegative")
    mx=mean(x for x,y in rows)
    my=mean(y for x,y in rows)
    denom=sum((x-mx)**2 for x,y in rows)+len(rows)*lam
    w=sum((x-mx)*(y-my) for x,y in rows)/denom if denom else 0
    return w,my-w*mx

def mse(rows,w,b):
    check_rows(rows)
    if not math.isfinite(w) or not math.isfinite(b):
        raise ValueError("finite model required")
    return mean((w*x+b-y)**2 for x,y in rows)

def evaluate(train,validation,test,lambdas):
    check_rows(train)
    check_rows(validation)
    check_rows(test)
    if not lambdas:
        raise ValueError("at least one lambda required")
    candidates=[]
    for lam in lambdas:
        w,b=fit(train,lam)
        candidates.append((mse(validation,w,b),lam,w,b))
    val,lam,w,b=min(candidates,key=lambda c:(c[0],c[1]))
    baseline=mean(y for x,y in train)
    return {
        "schema":1,"data_kind":"synthetic",
        "split_counts":{"train":len(train),"validation":len(validation),"test":len(test)},
        "selected_lambda":lam,"model":{"w":w,"b":b},
        "validation_mse":val,"test_mse":mse(test,w,b),
        "baseline_test_mse":mse(test,0,baseline),
    }

if __name__=="__main__":
    print(json.dumps(evaluate(TRAIN,VALIDATION,TEST,LAMBDAS),sort_keys=True,allow_nan=False))
