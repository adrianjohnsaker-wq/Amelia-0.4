"""Development-only schedule search; all choices fixed before fresh validation."""
import argparse,collections,json,random
from exact_filter import ExactCyclicObserver
from opaque_source import OpaqueCyclicSource,EMISSIONS,GOALS

SCHEDULES={
 'given':('ACT_ALPHA','PROBE_X','ACT_BETA','PROBE_Y','ACT_GAMMA','PROBE_Z','ACT_ALPHA','PROBE_X','PROBE_Y','ACT_BETA','PROBE_Z','ACT_GAMMA'),
 'probes_xyz':('PROBE_X','PROBE_Y','PROBE_Z'),
 'probes_xzy':('PROBE_X','PROBE_Z','PROBE_Y'),
 'acts_probes_a':('ACT_ALPHA','PROBE_X','PROBE_Z','ACT_BETA','PROBE_Y','PROBE_Z'),
 'acts_probes_b':('PROBE_Y','PROBE_X','ACT_GAMMA','PROBE_Z','PROBE_X','ACT_ALPHA'),
 'xz_y':('PROBE_X','PROBE_Z','PROBE_Y','PROBE_X','PROBE_Z'),
 'zxy_beta':('PROBE_Z','PROBE_X','PROBE_Y','ACT_BETA'),
 'xzy_alpha':('PROBE_X','PROBE_Z','PROBE_Y','ACT_ALPHA'),
 'yzyx':('PROBE_Y','PROBE_Z','PROBE_Y','PROBE_X'),
 'xyz_gamma':('PROBE_X','PROBE_Y','PROBE_Z','ACT_GAMMA'),
}


def top(p):return min(p,key=lambda k:(-p[k],k))


def run_case(rng,drive,schedule,train,counts):
    before,after=rng.sample(GOALS,2);switch=rng.randrange(7,12)
    source=OpaqueCyclicSource(seed=rng.randrange(2**48),active_goal=before,jevon_drive=drive)
    exact=ExactCyclicObserver(jevon_drive=drive);history=[];result=[]
    for t in range(switch+3):
        if t==switch:source.set_goal(after)
        act=schedule[t%len(schedule)];observed=source.step(act);exact.observe(act,observed);history.append((act,observed))
        if t not in (switch+1,switch+2):continue
        offset=t-switch;probe='PROBE_X' if offset==1 else 'PROBE_Z'
        actual=source.clone().step(probe);posterior=exact.goal_probabilities();forecast=exact.forecast(probe)
        # Same observable two-exchange history; offset is not supplied as input.
        key=(probe,tuple(history[-2:]))
        if train:counts[key][actual]+=1
        else:
            pool=counts.get(key,{})
            pred=min(EMISSIONS,key=lambda x:(-pool.get(x,0),x))
            result.append({'offset':offset,'goal':top(posterior)==after,'response':top(forecast)==actual,'baseline':pred==actual})
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--train',type=int,default=400);p.add_argument('--test',type=int,default=200)
    p.add_argument('--drive',required=True);p.add_argument('--seed',type=int,default=3707);a=p.parse_args()
    drive=json.load(open(a.drive))['drive_by_goal_and_phase'];out={}
    for name,schedule in SCHEDULES.items():
        counts=collections.defaultdict(collections.Counter)
        tr=random.Random(a.seed);te=random.Random(a.seed+1000000)
        for _ in range(a.train):run_case(tr,drive,schedule,True,counts)
        xs=[]
        for _ in range(a.test):xs.extend(run_case(te,drive,schedule,False,counts))
        by={}
        for offset in (1,2):
            z=[x for x in xs if x['offset']==offset];n=len(z)
            by[str(offset)]={'n':n,'oracle_goal_accuracy':sum(x['goal'] for x in z)/n,
                'oracle_response_accuracy':sum(x['response'] for x in z)/n,'baseline_accuracy':sum(x['baseline'] for x in z)/n}
        n=len(xs);out[name]={'schedule':schedule,'overall':{'n':n,'oracle_goal_accuracy':sum(x['goal'] for x in xs)/n,
          'oracle_response_accuracy':sum(x['response'] for x in xs)/n,'baseline_accuracy':sum(x['baseline'] for x in xs)/n},'offsets':by}
        print('Development schedule',name,by,flush=True)
    print('FINAL_JSON='+json.dumps({'status':'development_only','train':a.train,'test_sessions_per_schedule':a.test,'results':out},sort_keys=True),flush=True)

if __name__=='__main__':main()
