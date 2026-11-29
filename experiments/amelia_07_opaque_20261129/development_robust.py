"""Development test with an actually trained and smoothed short-history baseline."""
import argparse,json,random
from development_adaptive import select,top
from exact_filter import ExactCyclicObserver
from opaque_source import OpaqueCyclicSource,GOALS
from short_baseline import ShortWindowBaseline


def one(rng,drive,training,baseline,offset_count=5):
    old,new=rng.sample(GOALS,2);r=rng.randrange(7,12)
    offset=rng.randrange(offset_count)
    source=OpaqueCyclicSource(seed=rng.randrange(2**48),active_goal=old,jevon_drive=drive,emission_offset=offset)
    oracle=ExactCyclicObserver(jevon_drive=drive,emission_offsets=range(offset_count));history=[];out=[]
    for t in range(r+3):
        if t==r:source.set_goal(new)
        action=select(oracle,0.0);obs=source.step(action);oracle.observe(action,obs);history.append((action,obs))
        if t not in (r+1,r+2):continue
        offset=t-r;probe='PROBE_X' if offset==1 else 'PROBE_Z'
        if probe == select(oracle, 0.0):
            probe = 'PROBE_Z' if probe == 'PROBE_X' else 'PROBE_X'
        answer=source.clone().step(probe)
        if training:baseline.add(history,probe,answer)
        else:out.append({'offset':offset,'goal':top(oracle.goal_probabilities())==new,
            'oracle':top(oracle.forecast(probe))==answer,'baseline':top(baseline.predict(history,probe))==answer})
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--drive',required=True);p.add_argument('--train',type=int,default=1000);p.add_argument('--test',type=int,default=400);p.add_argument('--offset-count',type=int,default=5);p.add_argument('--out',required=True);a=p.parse_args()
    drive=json.load(open(a.drive))['drive_by_goal_and_phase'];baseline=ShortWindowBaseline()
    train=random.Random(730702);test=random.Random(1730702)
    for _ in range(a.train):one(train,drive,True,baseline,a.offset_count)
    xs=[]
    for _ in range(a.test):xs.extend(one(test,drive,False,baseline,a.offset_count))
    result={'status':'development_only','training_sessions':a.train,'test_sessions':a.test,'hidden_token_rotations':a.offset_count,'offsets':{}}
    for offset in (1,2):
        s=[x for x in xs if x['offset']==offset];n=len(s)
        result['offsets'][str(offset)]={'n':n,'oracle_goal_accuracy':sum(x['goal'] for x in s)/n,
             'oracle_response_accuracy':sum(x['oracle'] for x in s)/n,'baseline_response_accuracy':sum(x['baseline'] for x in s)/n}
    result['overall']={'n':len(xs),'oracle_goal_accuracy':sum(x['goal'] for x in xs)/len(xs),
        'oracle_response_accuracy':sum(x['oracle'] for x in xs)/len(xs),'baseline_response_accuracy':sum(x['baseline'] for x in xs)/len(xs)}
    open(a.out,'w').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
