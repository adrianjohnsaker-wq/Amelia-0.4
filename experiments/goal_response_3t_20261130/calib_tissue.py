"""GR3 calibration (development, unregistered): choose the tissue's injection strength so that the information
the cue adds to the tissue's next response beyond its last response (the GR2 measure, conditional on the previous
response, bits a step, minus the mean of circular-shift surrogates) matches the GR2 partner's development value
at kappa_B = 1.0 (0.04 to 0.12 bits by cued stance). Open-loop cues, uniform; no interface."""
import numpy as np, sys
N=10; K=8; DT=0.1; NOISE=0.35
STANCES=['attend','complement','avoid']
def build(seed):
    r=np.random.default_rng(seed); G=np.zeros((N,N))
    for i in range(N):
        for d,w in ((1,0.25),(2,0.08)):
            j=(i+d)%N; G[i,j]=G[j,i]=w*(0.7+0.6*r.random())
    E=r.normal(0,1,N)
    return G,E
def substep(V,E,G,I,noise):
    for k in range(K):
        gj=G@V-G.sum(1)*V
        V=V+DT*(-(V-E)+gj+I)+np.sqrt(DT)*NOISE*noise[k]
    return V
def episode(seed,stance,strength,T=24):
    G,E=build(seed); nr=np.random.default_rng(seed+7)
    V=E.copy(); cues=[]; resp=[]
    for s in range(T):
        z=int(nr.integers(N)); I=np.zeros(N)
        if stance=='attend': I[z]=strength
        elif stance=='complement': I[9-z]=strength
        elif stance=='avoid': I[z]=-strength
        V=substep(V,E,G,I,nr.normal(size=(K,N)))
        E=E+0.05*(V-E)           # the prepattern keeps what reached it
        cues.append(z); resp.append(int(np.argmax(V)))
    return cues,resp
def cond_mi(c,r,prev):
    # I(cue ; resp | prev) in bits, with counts
    from collections import Counter
    n=len(c); tot=0.0
    for p in range(N):
        idx=[i for i in range(n) if prev[i]==p]
        if len(idx)<20: continue
        pc=Counter(c[i] for i in idx); pr=Counter(r[i] for i in idx); pj=Counter((c[i],r[i]) for i in idx)
        m=len(idx)
        for (a,b),k in pj.items():
            tot+= (k/n)*np.log2((k/m)/((pc[a]/m)*(pr[b]/m)))
    return tot
def measure(strength,stance,E_=200):
    C=[];R=[];P=[];ds=[]
    for e in range(E_):
        c,r=episode(5000+e,stance,strength)
        prev=[0]+r[:-1]
        C+=c[1:];R+=r[1:];P+=prev[1:]
    base=cond_mi(C,R,P)
    # circular shift of cues within each episode (same marginal, broken pairing)
    sur=[]
    for k in range(10):
        Cs=[];
        for e in range(E_):
            c,_=episode(5000+e,stance,strength)
            Cs+=list(np.roll(c,k*5+3)[1:])
        sur.append(cond_mi(Cs,R,P))
    return base-np.mean(sur)
if __name__=='__main__':
    for s in [float(x) for x in sys.argv[1:]]:
        vals={st:measure(s,st) for st in STANCES}
        print(f"strength {s:5.2f}  "+"  ".join(f"{k} {v:+.4f}" for k,v in vals.items())+f"  mean {np.mean(list(vals.values())):+.4f}")
