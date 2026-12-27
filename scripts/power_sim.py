"""Power of the goal-level sign-flip test in PROTOCOL.md section 7 (simulated; no benchmark data used)."""
import numpy as np
rng=np.random.default_rng(7)
def sig(x): return 1/(1+np.exp(-x))
def power(G,M,T,gap,sd_gd,base=1.6,sd_g=1.5,R=600,P=600):
    # find logit shift giving the marginal gap
    z=rng.normal(size=20000)*sd_g; w=rng.normal(size=20000)*sd_gd
    b=base
    lo,hi=0,6
    for _ in range(30):
        m=(lo+hi)/2
        if (sig(b+z)-sig(b+z+w-m)).mean()<gap: lo=m
        else: hi=m
    s=(lo+hi)/2 if gap else 0
    d=[]
    for _ in range(R):
        g=rng.normal(size=G)*sd_g
        pm=sig(b+g); pd=sig(b+g+rng.normal(size=G)*sd_gd-s)
        n=M*T; d.append(rng.binomial(n,pd)/n-rng.binomial(n,pm)/n)
    d=np.array(d); S=rng.choice([-1,1],size=(P,G))
    obs=abs(d.mean(1)); null=abs(d@S.T/G); p=((null>=obs[:,None]-1e-12).sum(1)+1)/(P+1)
    return (p<.025).mean(), d.std(1).mean()
for G in(42,60,90):
  for M,T in((2,3),(2,2),(1,3)):
    print(G,M,T,{(gap,sd):tuple(round(float(v),2) for v in power(G,M,T,gap,sd)) for gap in(.10,.15,.20) for sd in(.5,1.0)})
print('null',power(42,2,3,0,0))
print('understanding 4 models x1',{gap:power(42,4,1,gap,.5)[0] for gap in(.1,.15,.2)})
