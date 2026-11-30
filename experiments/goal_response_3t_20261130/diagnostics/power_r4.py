import random, numpy as np, analyse_gr3t as A
eps,_,_,_,_ = A.load(['/home/claude/r3train/block%d' % b for b in range(6, 22)])
print("training episodes", len(eps))
gaps=[]
for k,e in enumerate(eps):
    ev=e["arms"]["L"]["events"]; cues=[int(x["origin"]) for x in ev][1:]; r=list(e["x_live"])
    rng=random.Random(A.SEED+1000+k); nulls=[]
    for _ in range(20):
        q=r[:]; rng.shuffle(q); nulls.append(A.cond_mi_pooled(cues,q[1:],q[:-1]))
    gaps.append(A.cond_mi_pooled(cues,r[1:],r[:-1])-np.mean(nulls))
g=np.array(gaps)
print("all 192: mean %.4f sd per-episode %.4f" % (g.mean(), g.std(ddof=1)))
for start in (0,48,96,144):
    print("blocks slice %d-%d mean %.4f" % (start, start+48, g[start:start+48].mean()))
rng=np.random.default_rng(1)
def passes(sub):
    m=sub.mean()
    bs=[sub[rng.integers(0,len(sub),len(sub))].mean() for _ in range(1000)]
    lo=np.percentile(bs,2.5)
    return m>=0.10 and lo>0.05
for n in (48,96,144,192):
    p=np.mean([passes(g[rng.choice(len(g),n,replace=False)]) for _ in range(400)])
    print("N=%d episodes: P(pass O2 rule) = %.2f (using all 192 as the population)" % (n,p))
