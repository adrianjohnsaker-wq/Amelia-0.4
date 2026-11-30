"""GR3 development look (unregistered): a gap-junction tissue as partner.
Ten cells on a ring with second-neighbour links; membrane voltage V, leak toward a
private resting prepattern E, gap-junction coupling G, slow homeostatic adaptation of E.
Cue: the interface's zone z injects current into cell z through a stance-dependent route:
 attend -> cell z depolarised; complement -> cell 9-z depolarised;
 avoid -> cell z hyperpolarised; indifferent -> no injection.
Response symbol: the most depolarised cell after K substeps (argmax V)."""
import numpy as np, sys
N=10; K=8; dt=0.1
ST=['attend','complement','avoid','indifferent']
def make(seed):
    r=np.random.default_rng(seed)
    G=np.zeros((N,N))
    for i in range(N):
        for d,w in ((1,0.25),(2,0.08)):
            G[i,(i+d)%N]=G[(i+d)%N,i]=w*(0.7+0.6*r.random())
    E=r.normal(0,1,N); V=E.copy()
    return dict(G=G,E=E,V=V,r=r)
def step(t,z,stance,noise):
    G,E,V=t['G'],t['E'],t['V'].copy()
    I=np.zeros(N)
    if z is not None:
        if stance=='attend': I[z]=+1.5
        elif stance=='complement': I[9-z]=+1.5
        elif stance=='avoid': I[z]=-1.5
    for k in range(K):
        gj=G@V-G.sum(1)*V
        V=V+dt*(-(V-E)+gj+I)+np.sqrt(dt)*0.35*noise[k]
    t['E']=E+0.05*(V-E)            # homeostatic drift: the tissue keeps what reached it
    t['V']=V
    return int(np.argmax(V)),V
def episode(seed,stance,T=24,cue_fn=None):
    t=make(seed); nr=np.random.default_rng(seed+7)
    zs=[];cues=[];intv=[]
    z=int(nr.integers(N))
    for s in range(T):
        noise=nr.normal(size=(K,N))
        snap={k:(v.copy() if isinstance(v,np.ndarray) else v) for k,v in t.items() if k!='r'}
        # exact intervention: same state, same noise, cue vs no cue
        t0={**{k:v.copy() for k,v in snap.items()},'r':None}
        _,V0=step(t0,None,stance,noise)
        resp,V1=step(t,z,stance,noise)
        intv.append(np.abs(V1-V0).sum()); cues.append(z); zs.append(resp)
        z=cue_fn(resp,s,nr) if cue_fn else int(nr.integers(N))
    return cues,zs,intv
def mi(x,y):
    x=np.array(x);y=np.array(y);n=len(x)
    j=np.zeros((N,N))
    for a,b in zip(x,y): j[a,b]+=1
    j/=n;px=j.sum(1);py=j.sum(0);m=0
    for a in range(N):
        for b in range(N):
            if j[a,b]>0:m+=j[a,b]*np.log2(j[a,b]/(px[a]*py[b]))
    return m
def corrected(cues,resps,R=20):
    base=mi(cues,resps); sur=[mi(np.roll(cues,k*37+5),resps) for k in range(R)]
    return base-np.mean(sur), base>max(sur)
out={}
for st in ST:
    C=[];Z=[];I=[]
    for e in range(400):
        c,z,i=episode(1000+e,st); C+=c;Z+=z;I+=i
    out[st]=(C,Z)
    cb,ab=corrected(C,Z)
    print(f"{st:12s} V2 mean |dV| from cue {np.mean(I):.3f}   info cue->response {cb:+.4f} bits above_every_surrogate={ab}")
# stance readability from (cue,response) pairs: naive Bayes table learned on 300 eps, tested on held-out 100
def table(C,Z):
    t=np.ones((N,N));
    for a,b in zip(C,Z): t[a,b]+=1
    return np.log(t/t.sum(1,keepdims=True))
tabs={st:table(out[st][0][:300*24],out[st][1][:300*24]) for st in ST}
for L in (6,12,24):
    acc=0;tot=0
    for k,st in enumerate(ST):
        C,Z=out[st]
        for e in range(300,400):
            c=C[e*24:e*24+L]; z=Z[e*24:e*24+L]
            sc=[sum(tabs[s][a,b] for a,b in zip(c,z)) for s in ST]
            acc+=int(np.argmax(sc)==k); tot+=1
    print(f"stance read from {L} cue/response pairs: {acc/tot:.3f} (chance 0.25)")
