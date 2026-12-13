"""Complete the functions before comparing with reference.py."""
from statistics import mean
import math
import json

TRAIN=[(0,1),(1,3),(2,5),(3,7),(4,10),(5,11),(6,13),(7,15)]
VALIDATION=[(8,17),(9,19),(10,21)]
TEST=[(11,23),(12,25),(13,27)]
LAMBDAS=(0,0.1,1)

def fit(rows,lam):
    # TODO: validate input, center x/y, fit slope and unpenalized intercept.
    # For a constant x and zero penalty, choose slope 0.
    raise NotImplementedError

def mse(rows,w,b):
    # TODO: mean squared residual; reject empty/nonfinite input.
    raise NotImplementedError

def evaluate(train,validation,test,lambdas):
    # TODO: fit only train, select on validation, evaluate selected model on test.
    # Compare against the train-target mean baseline. Return schema-1 report.
    raise NotImplementedError

if __name__=="__main__":
    print(json.dumps(evaluate(TRAIN,VALIDATION,TEST,LAMBDAS),sort_keys=True,allow_nan=False))
