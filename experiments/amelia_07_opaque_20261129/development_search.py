"""Search fixed opaque-action schedules on development simulations only."""
import argparse,collections,json,random
from development_schedules import run_case
from opaque_source import ACTIONS

p=argparse.ArgumentParser();p.add_argument('--drive',required=True);p.add_argument('--train',type=int,default=300)
p.add_argument('--test',type=int,default=180);p.add_argument('--schedules',type=int,default=30);a=p.parse_args()
drive=json.load(open(a.drive))['drive_by_goal_and_phase'];rng=random.Random(701)
schedules=set()
while len(schedules)<a.schedules:
 x=tuple(rng.choice(ACTIONS) for _ in range(6))
 if len(set(x))>=4 and sum(y.startswith('PROBE_') for y in x)>=3:schedules.add(x)
results=[]
for schedule in sorted(schedules):
 counts=collections.defaultdict(collections.Counter);train=random.Random(48071);test=random.Random(148071)
 for _ in range(a.train):run_case(train,drive,schedule,True,counts)
 all=[]
 for _ in range(a.test):all.extend(run_case(test,drive,schedule,False,counts))
 n=len(all);first=[x for x in all if x['offset']==1];second=[x for x in all if x['offset']==2]
 result={'schedule':schedule,'goal':sum(x['goal'] for x in all)/n,'response':sum(x['response'] for x in all)/n,
         'baseline':sum(x['baseline'] for x in all)/n,
         'goal_early':sum(x['goal'] for x in first)/len(first),'goal_late':sum(x['goal'] for x in second)/len(second)}
 results.append(result);print('Development candidate',len(results),'of',a.schedules,flush=True)
print('FINAL_JSON='+json.dumps({'status':'development_only','train':a.train,'test_sessions':a.test,'results':results},sort_keys=True),flush=True)
