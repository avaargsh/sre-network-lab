"""阶段一：计费与数值可靠性 — synthetic instructional data only."""
from decimal import Decimal, ROUND_HALF_UP
import math

def fare(km):
    km=Decimal(str(km))
    if not km.is_finite() or km<0:
        raise ValueError("distance must be finite and nonnegative")
    return Decimal("10")+Decimal("2")*max(Decimal(0),km-Decimal("3"))

def billed(km):
    return fare(km).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)

def budget_distance(budget):
    budget=Decimal(str(budget))
    if not budget.is_finite() or budget<=10:
        raise ValueError("budget must exceed base fare")
    lo,hi=Decimal(3),Decimal(3)+(budget-10)+1
    for _ in range(50):
        mid=(lo+hi)/2
        if fare(mid)<=budget: lo=mid
        else: hi=mid
    assert fare(lo)<=budget<fare(hi)
    return lo,hi

def rotate(x,y,theta):
    c,s=math.cos(theta),math.sin(theta)
    return x*c-y*s,x*s+y*c

assert billed("3.0025")==Decimal("10.01")
assert billed(0)==billed(3)==Decimal("10.00")
for bad in ("NaN","Infinity",-1):
    try: fare(bad)
    except ValueError: pass
    else: raise AssertionError("invalid distance accepted")
lo,hi=budget_distance("19.50")
assert lo<=Decimal("7.75")<hi and hi-lo<Decimal("1e-12")
for deg in (0,30,90,180):
    xy=rotate(3,4,math.radians(deg))
    assert math.isclose(math.hypot(*xy),5,abs_tol=1e-12)
print("预算距离区间",lo,hi,"账单示例",billed("3.0025"))
print("MATH-PROJECT-1 PASS")
