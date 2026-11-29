"""Development-only ideal-observer action selection without knowing rupture."""
import argparse,collections,json,math,random
import numpy as np
from exact_filter import ExactCyclicObserver,vector_transition
from opaque_source import OpaqueCyclicSource,ACTIONS,EMISSIONS,GOALS


def H(x):
 p=np.asarray(x);p=p[p>0]
 return -float(np.sum(p*np.log(p)))


def select(f,weight):
    goals=f.current_goals();prior=np.bincount(goals,weights=f.weights,minlength=8);h=H(prior)
    scores={}
    for a in ACTIONS:
        newphase,em,_=vector_transition(goals,f.phase,f.tension,a,f.jevon_drive,f.offset)
        goal_joint=np.bincount(goals*5+em,weights=f.weights,minlength=40).reshape(8,5)
        state_prior=np.bincount(goals*9+newphase,weights=f.weights,minlength=72)
        state_joint=np.bincount((goals*9+newphase)*5+em,weights=f.weights,minlength=360).reshape(72,5)
        ent_goal=ent_state=0.
        for j in range(5):
            p=float(goal_joint[:,j].sum())
            if p:ent_goal+=p*H(goal_joint[:,j]/p);ent_state+=p*H(state_joint[:,j]/p)
        scores[a]=(1-weight)*(h-ent_goal)+weight*(H(state_prior)-ent_state)
    return min(ACTIONS,key=lambda a:(-scores[a],a))


def top(p):return min(p,key=lambda k:(-p[k],k))


def one(rng,drive,weight,training,counts):
    old,new=rng.sample(GOALS,2);r=rng.randrange(7,12)
    source=OpaqueCyclicSource(seed=rng.randrange(2**48),active_goal=old,jevon_drive=drive)
    oracle=ExactCyclicObserver(jevon_drive=drive);history=[];out=[]
    for t in range(r+3):
        if t==r:source.set_goal(new)
        action=select(oracle,weight);obs=source.step(action);oracle.observe(action,obs);history.append((action,obs))
        if t not in (r+1,r+2):continue
        offset=t-r;probe='PROBE_X' if offset==1 else 'PROBE_Z';answer=source.clone().step(probe)
        cp=oracle.forecast(probe);gp=oracle.goal_probabilities();key=(probe,tuple(history[-2:]))
        if training:counts[key][answer]+=1
        else:
            vals=counts.get(key,{})
            base=min(EMISSIONS,key=lambda k:(-vals.get(k,0),k))
            out.append({'offset':offset,'goal':top(gp)==new,'response':top(cp)==answer,'baseline':base==answer})
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--drive',required=True);p.add_argument('--train',type=int,default=200);p.add_argument('--test',type=int,default=200);a=p.parse_args()
    drive=json.load(open(a.drive))['drive_by_goal_and_phase'];result={}
    for weight in (0.0,.5,1.0):
        counts=collections.defaultdict(collections.Counter);train=random.Random(77071);test=random.Random(177071)
        for _ in range(a.train):one(train,drive,weight,True,counts)
        xs=[]
        for _ in range(a.test):xs.extend(one(test,drive,weight,False,counts))
        n=len(xs);result[str(weight)]={'n':n,'goal':sum(x['goal'] for x in xs)/n,
            'response':sum(x['response'] for x in xs)/n,'baseline':sum(x['baseline'] for x in xs)/n,
            'early_goal':sum(x['goal'] for x in xs if x['offset']==1)/a.test,
            'late_goal':sum(x['goal'] for x in xs if x['offset']==2)/a.test}
        print('Development information weighting',weight,result[str(weight)],flush=True)
    print('FINAL_JSON='+json.dumps({'status':'development_only','results':result},sort_keys=True))

if __name__=='__main__':main()
