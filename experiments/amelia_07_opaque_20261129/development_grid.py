"""Development-only comparison of early opaque-source information and baselines."""
import argparse,collections,json,random
from exact_filter import ExactCyclicObserver
from opaque_source import OpaqueCyclicSource,ACTIONS,EMISSIONS,GOALS

SCHEDULE=('ACT_ALPHA','PROBE_X','ACT_BETA','PROBE_Y','ACT_GAMMA','PROBE_Z',
          'ACT_ALPHA','PROBE_X','PROBE_Y','ACT_BETA','PROBE_Z','ACT_GAMMA')
PROBES=('PROBE_X','PROBE_Y','PROBE_Z')


def top(p):return min(p,key=lambda k:(-p[k],k))


def simulate(rng,drive,training,counts):
    before,after=rng.sample(GOALS,2);switch=rng.randrange(7,12)
    source=OpaqueCyclicSource(seed=rng.randrange(2**48),active_goal=before,jevon_drive=drive)
    ideal=ExactCyclicObserver(jevon_drive=drive);history=[];out=[]
    for t in range(switch+3):
        if t==switch:source.set_goal(after)
        action=SCHEDULE[t%len(SCHEDULE)];observed=source.step(action)
        ideal.observe(action,observed);history.append((action,observed))
        if t not in (switch+1,switch+2):continue
        for probe in PROBES:
            actual=source.clone().step(probe);dist=ideal.forecast(probe);goal=ideal.goal_probabilities()
            for order in (0,1,2):
                context=tuple(history[-order:]) if order else ()
                key=(probe,context)
                if training:counts[key][actual]+=1
                else:
                    values=counts.get(key,{})
                    predicted=min(EMISSIONS,key=lambda x:(-values.get(x,0),x))
                    out.append({'offset':t-switch,'probe':probe,'order':order,
                                'goal_correct':top(goal)==after,
                                'response_correct':top(dist)==actual,
                                'baseline_correct':predicted==actual})
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--train',type=int,default=1000);p.add_argument('--test',type=int,default=400)
    p.add_argument('--seed',type=int,default=2707);p.add_argument('--drive',required=True);a=p.parse_args()
    table=json.load(open(a.drive))['drive_by_goal_and_phase'];counts=collections.defaultdict(collections.Counter)
    train_rng=random.Random(a.seed);test_rng=random.Random(a.seed+1000000)
    for _ in range(a.train):simulate(train_rng,table,True,counts)
    results=[]
    for _ in range(a.test):results.extend(simulate(test_rng,table,False,counts))
    rows={}
    for offset in (1,2):
        for probe in PROBES:
            rows['offset%d_%s'%(offset,probe)]={}
            for order in (0,1,2):
                xs=[x for x in results if x['offset']==offset and x['probe']==probe and x['order']==order];n=len(xs)
                rows['offset%d_%s'%(offset,probe)][str(order)]={'n':n,'ideal_goal_accuracy':sum(x['goal_correct'] for x in xs)/n,
                    'ideal_response_accuracy':sum(x['response_correct'] for x in xs)/n,
                    'baseline_accuracy':sum(x['baseline_correct'] for x in xs)/n}
    print(json.dumps({'status':'development_only','source':'cyclic rules with Jevon-derived emission drive',
        'train':a.train,'test_sessions':a.test,'baseline':'short-window context from public actions and opaque emissions',
        'rows':rows},indent=2,sort_keys=True))

if __name__=='__main__':main()
