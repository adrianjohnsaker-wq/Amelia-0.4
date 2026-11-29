"""Exploratory session-clustered early-vs-later response comparisons."""
import collections,gzip,json,random,sys
from pathlib import Path
root=Path(sys.argv[1]);records=collections.defaultdict(lambda:{'frames':[]})
for path in sorted(root.glob('matched-eval-*/journal.jsonl.gz')):
 with gzip.open(path,'rt') as f:
  for line in f:
   e=json.loads(line);cid=e['case_id'];kind=e['kind']
   if cid is None:continue
   c=records[cid]
   if kind=='forecast_lock':c['frames'].append({'lock':e['data']['payload']})
   elif kind=='source_responses':c['frames'][-1]['source']=e['data']
   elif kind=='source_reveal':c['private']=e['data']['private']
   elif kind=='completed':c['complete']=True
cases=[c for c in records.values() if c.get('complete')];assert len(cases)==80
arms=('dynamic','fixed','no_mesh','linguistic','history_maze')
def top(d):return min(d,key=lambda x:(-d[x],x))
def boot(v,seed):
 r=random.Random(seed);n=len(v);x=sorted(sum(v[r.randrange(n)] for _ in range(n))/n for _ in range(5000));return [x[124],x[4874]]
out={'status':'posthoc_exploratory','n':80,'phases':{}}
for label,lo,hi in [('post_1_to_3',0,3),('post_4_to_6',3,6),('post_7_to_9',6,9),('post_10_to_14',9,14)]:
 data={arm:[] for arm in arms}
 for c in cases:
  r=c['private']['rupture_turn']
  for arm in arms:
   bits=[]
   for f in c['frames'][r+lo:r+hi]:
    p=f['lock']['matched_predictions'][arm]['alternative_response_probabilities'];bits.append(int(top(p)==f['source']['alternative']['response']))
   data[arm].append(sum(bits)/len(bits))
 entry={'turns_per_session':hi-lo,'correct':{a:round(sum(data[a])*(hi-lo)) for a in arms},'total':80*(hi-lo),'comparisons':{}}
 for i,arm in enumerate(arms[1:]):
  d=[x-y for x,y in zip(data['dynamic'],data[arm])]
  entry['comparisons']['dynamic_minus_'+arm]={'difference':sum(d)/80,'paired_session_bootstrap_95_ci':boot(d,13200+i+lo*10)}
 out['phases'][label]=entry
print(json.dumps(out,indent=2,sort_keys=True))
