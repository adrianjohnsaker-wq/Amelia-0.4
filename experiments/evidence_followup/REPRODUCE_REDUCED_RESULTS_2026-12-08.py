"""Recompute registered primary contrasts from the public reduced seed data.

Python 3 only. This independently checks reduction/analysis, not the simulator.
Run: python REPRODUCE_REDUCED_RESULTS_2026-12-08.py CYBERGOTHIC_REDUCED_SEED_DATA_2026-12-08.json
"""
import json,random,sys

B=20000

def bootstrap(vectors,seed,scale=1.,sided='two'):
 n=len(next(iter(vectors.values())));rng=random.Random(seed);out={k:[] for k in vectors}
 for _ in range(B):
  indices=[rng.randrange(n) for _ in range(n)]
  for k,v in vectors.items():out[k].append(scale*sum(v[i] for i in indices)/n)
 result={}
 for k,v in vectors.items():
  ordered=sorted(out[k]);lo=sum(x<=0 for x in ordered);hi=sum(x>=0 for x in ordered)
  p=((1+lo)/(B+1) if sided=='one' else min(1,2*(1+min(lo,hi))/(B+1)))
  result[k]={'mean':scale*sum(v)/n,'interval95':[ordered[int(.025*B)],ordered[int(.975*B)-1]],'p':p}
 return result

D=json.load(open(sys.argv[1],encoding='utf8'))
r=sorted(D['wiring'],key=lambda x:x['seed']);assert len(r)==64
V={'random_closed_minus_canonical':[],'random_open_minus_closed':[]}
for row in r:
 def diff(arm):return sum(row[arm][f'P2_{m}']['entropy'] for m in (0,1))/2-sum(row[arm][f'P12_{m}']['entropy'] for m in (0,1))/2
 a,b,c=map(diff,('canonical_closed','random_closed','random_open'))
 V['random_closed_minus_canonical'].append(b-a);V['random_open_minus_closed'].append(c-b)
output={'wiring':bootstrap(V,'closed-furnace-control-v1-2026-12-07')}
r=[x for x in sorted(D['r4_repeated'],key=lambda x:x['seed']) if x['eligible']]
V={'interaction':[(x['arms']['slide_normal']['survived']-x['arms']['jump_normal']['survived'])-(x['arms']['slide_suppressed']['survived']-x['arms']['jump_suppressed']['survived']) for x in r]}
output['r4_repeated']=bootstrap(V,'r4-policy-hazard-v1-2026-12-08',100)
r=[x for x in sorted(D['r4_single_action'],key=lambda x:x['seed']) if x['eligible']]
V={'suppression_minus_execution':[],'slide_minus_jump':[],'interaction':[]}
for x in r:
 a=x['arms'];ss=a['slide_like_suppress']['survived'];se=a['slide_like_execute']['survived'];js=a['jump_like_suppress']['survived'];je=a['jump_like_execute']['survived']
 V['suppression_minus_execution'].append(((ss+js)-(se+je))/2);V['slide_minus_jump'].append(((ss+se)-(js+je))/2);V['interaction'].append((ss-se)-(js-je))
output['r4_single_action']=bootstrap(V,'r4-factorial-v1-2026-12-07',100)
r=[x for x in sorted(D['birth'],key=lambda x:x['seed']) if x['eligible']]
V={'ruptured_minus_intact':[],'active_minus_intact':[]}
for x in r:
 a=x['arms'];V['ruptured_minus_intact'].append(a['ruptured_transfer']['births']-a['intact_transfer']['births']);V['active_minus_intact'].append(a['active_transfer']['births']-a['intact_transfer']['births'])
output['birth']=bootstrap(V,'R6-birth-silence-v1-2026-12-07',sided='one')
output['birth_joint_p']=max(v['p'] for v in output['birth'].values())
print(json.dumps(output,sort_keys=True,indent=2))
