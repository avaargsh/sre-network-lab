"""阶段二：动态系统与误差分析 — synthetic instructional data only."""
import math
def exact(t): return 1-math.exp(-t)
def euler(dt,n):
    y=0.
    for _ in range(n): y+=dt*(1-y)
    return y
def midpoint(f,a,b,n):
    dx=(b-a)/n
    return math.fsum(f(a+(i+.5)*dx)*dx for i in range(n))
errors=[]
for n in (4,8,16,32):
    dt=2/n
    y=euler(dt,n)
    errors.append(abs(y-exact(2)))
    print("t=2", "steps",n,"error",errors[-1])
assert all(b<a for a,b in zip(errors,errors[1:]))
h=1e-5
derivative=(exact(1+h)-exact(1-h))/(2*h)
assert math.isclose(derivative,math.exp(-1),rel_tol=1e-9)
area=midpoint(exact,0,2,1000)
assert abs(area-(1+math.exp(-2)))<1e-6
assert abs(euler(2,20)-1)==1
assert abs(euler(2.1,20)-1)>1
R=[[0,-1],[1,0]]
x=[3,4]
y=[sum(a*b for a,b in zip(row,x)) for row in R]
assert y==[-4,3] and math.hypot(*y)==math.hypot(*x)
print("累计响应",area,"旋转结果",y)
print("MATH-PROJECT-2 PASS")
