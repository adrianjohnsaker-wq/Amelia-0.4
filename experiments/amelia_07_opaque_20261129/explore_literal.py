"""Development-only assessment of the user's literal cyclic transition rules."""
import argparse
import collections
import json
import random
from exact_filter import ExactCyclicObserver
from opaque_source import OpaqueCyclicSource,ACTIONS,EMISSIONS,GOALS

SCHEDULE=('ACT_ALPHA','PROBE_X','ACT_BETA','PROBE_Y','ACT_GAMMA','PROBE_Z',
          'ACT_ALPHA','PROBE_X','PROBE_Y','ACT_BETA','PROBE_Z','ACT_GAMMA')


def top(p):return min(p,key=lambda k:(-p[k],k))


def simulate(rng,mode,counts=None):
    before,after=rng.sample(GOALS,2);switch=rng.randrange(7,12)
    source=OpaqueCyclicSource(seed=rng.randrange(2**48),active_goal=before)
    ideal=ExactCyclicObserver();history=[];metrics=[]
    # At each offset there have been the switch-turn response plus the
    # specified number of following source responses: 2 or 3 in total.
    for t in range(switch+3):
        if t==switch:source.set_goal(after)
        action=SCHEDULE[t%len(SCHEDULE)];obs=source.step(action)
        ideal.observe(action,obs);history.append((action,obs))
        if t in (switch+1,switch+2):
            cf='PROBE_Z' if (t-switch)==1 else 'PROBE_X'
            actual=source.clone().step(cf);oracle=ideal.forecast(cf);goalp=ideal.goal_probabilities()
            # Current action and last emission only; no source state/goal.
            key=(history[-1][1],cf)
            if mode=='train':counts[key][actual]+=1
            else:
                vals=counts.get(key,{})
                baseline=min(EMISSIONS,key=lambda x:(-vals.get(x,0),x))
                metrics.append({'offset':t-switch,'ideal_response_correct':top(oracle)==actual,
                    'ideal_goal_correct':top(goalp)==after,'baseline_correct':baseline==actual,
                    'true_response_probability':oracle[actual]})
    return metrics


def main():
    p=argparse.ArgumentParser();p.add_argument('--train',type=int,default=1000);p.add_argument('--test',type=int,default=400)
    p.add_argument('--seed',type=int,default=1707);a=p.parse_args()
    train_rng=random.Random(a.seed);test_rng=random.Random(a.seed+1000000)
    counts=collections.defaultdict(collections.Counter)
    for _ in range(a.train):simulate(train_rng,'train',counts)
    by_offset={1:[],2:[]}
    for _ in range(a.test):
        for item in simulate(test_rng,'test',counts):by_offset[item['offset']].append(item)
    result={'status':'development_only','source':'literal cyclic dynamics without Jevon','train':a.train,'test_sessions':a.test,
      'baseline':'one previous opaque emission + proposed action, with training-majority prediction',
      'observer':'exact known-source posterior with hidden switch time and hidden phase',
      'offsets':{}}
    for offset,items in by_offset.items():
        n=len(items);result['offsets'][str(offset)]={'n':n,
          'ideal_response_accuracy':sum(x['ideal_response_correct'] for x in items)/n,
          'ideal_goal_accuracy':sum(x['ideal_goal_correct'] for x in items)/n,
          'baseline_response_accuracy':sum(x['baseline_correct'] for x in items)/n}
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
