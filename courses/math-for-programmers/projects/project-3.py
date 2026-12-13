"""阶段三：合成监控数据分析 — synthetic instructional data only."""
import math,cmath,random
from statistics import mean
prior,sensitivity,fpr=.01,.95,.05
posterior=prior*sensitivity/(prior*sensitivity+(1-prior)*fpr)
assert math.isclose(posterior,95/590)
def q(values,p):
    assert values and 0<p<=1
    return sorted(values)[math.ceil(p*len(values))-1]
assert q([1]*100+[1000],.95)==1
N=32
signal=[math.sin(2*math.pi*3*i/N)+.5*math.sin(2*math.pi*7*i/N) for i in range(N)]
spectrum=[sum(x*cmath.exp(-2j*math.pi*k*i/N) for i,x in enumerate(signal)) for k in range(N)]
inverse=[sum(x*cmath.exp(2j*math.pi*k*i/N) for k,x in enumerate(spectrum))/N for i in range(N)]
assert max(abs(x-y) for x,y in zip(signal,inverse))<1e-12
assert math.isclose(sum(x*x for x in signal),sum(abs(x)**2 for x in spectrum)/N)
assert math.isclose(2*abs(spectrum[3])/N,1)
assert math.isclose(2*abs(spectrum[7])/N,.5)
rng=random.Random(42)
train=[(i/10,2*(i/10)+1+rng.uniform(-.05,.05)) for i in range(20)]
holdout=[(i/10,2*(i/10)+1+rng.uniform(-.05,.05)) for i in range(20,30)]
xm,ym=mean(x for x,y in train),mean(y for x,y in train)
w=sum((x-xm)*(y-ym) for x,y in train)/sum((x-xm)**2 for x,y in train)
b=ym-w*xm
def mse(rows): return mean((w*x+b-y)**2 for x,y in rows)
assert mse(train)<.01 and mse(holdout)<.02
print("Bayes",posterior,"P95",q([1]*100+[1000],.95),"train MSE",mse(train),"holdout MSE",mse(holdout))
print("MATH-PROJECT-3 PASS")
