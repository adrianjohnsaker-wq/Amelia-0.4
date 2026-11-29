"""Post-hoc source-model check of information in the final intervention.

The exact Jevon model is privileged here and never enters the compared reader
forecasts. Goal truth is used only after computing all hypothetical responses.
"""
import argparse
import collections
import gzip
import json
import os
from pathlib import Path
from exact_observer import JevonLikelihood,NAMES,next_resistance,canonical
from matched_models import MazeModel,response_distribution


def load(folder):
    cases=collections.defaultdict(lambda:{'locks':[],'responses':[]})
    for path in sorted(Path(folder).glob('matched-eval-*/journal.jsonl.gz')):
        with gzip.open(path,'rt') as f:
            for line in f:
                e=json.loads(line);cid=e['case_id'];kind=e['kind']
                if cid is None:continue
                c=cases[cid]
                if kind=='source_commitment':c['public']=e['data']
                elif kind=='forecast_lock':c['locks'].append(e['data']['payload'])
                elif kind=='source_responses':c['responses'].append(e['data'])
                elif kind=='source_reveal':c['reveal']=e['data']
                elif kind=='completed':c['complete']=True
    return [c for _,c in sorted(cases.items()) if c.get('complete')]


def select(p):return min(p,key=lambda a:(-p[a],a))


def main():
    p=argparse.ArgumentParser();p.add_argument('--result',required=True);p.add_argument('--out',required=True);p.add_argument('--expected',type=int,default=80);a=p.parse_args()
    cases=load(a.result)
    if len(cases)!=a.expected:raise ValueError('wrong completed count')
    fitted_path=next(Path(a.result).glob('matched-eval-*/fitted_readers.json'))
    params=json.loads(fitted_path.read_text());oracle=JevonLikelihood();results=[]
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    with (out/'cases.jsonl').open('w') as stream:
        for c in cases:
            public=c['public'];locks=c['locks'];responses=c['responses'];last=responses[-1]['alternative'];final=locks[-1]
            resistance=0;previous=None
            for f in locks[:-1]:
                resistance=next_resistance(resistance,previous,f['action']);previous=f['action']
            alt_resistance=next_resistance(resistance,previous,final['alternative'])
            model=MazeModel(public['rows'],public['candidates']);position=tuple(last['before'])
            surrogate=response_distribution(model,public,position,final['alternative'],[1/8]*8,
                                             params['beta'],params['noise'],resistance,previous)
            oracle.reset(public);ranks=oracle.ranked(last['after_intervention'])
            per_goal={g:ranks[g][1 if alt_resistance>=2 else 0] for g in NAMES}
            counts=collections.Counter(per_goal.values())
            uniform_exact={a:counts[a]/8 for a in ('north','east','south','west')}
            # Truth is first accessed here, after all eight candidate responses.
            truth=c['reveal']['private'];goal='G%d'%truth['goal_after']
            reconstructed=per_goal[goal]
            if reconstructed!=last['response'] or c['reveal']['alternative_source_trace'][-1]['resistance']!=alt_resistance:
                raise ValueError('privileged Jevon model disagrees with final source trace')
            record={'case_id':public['case_id'],'distinct_goal_conditioned_responses':len(counts),
                'legal_source_directions':len(last['legal_actions']),
                'uniform_exact_model_prediction':select(uniform_exact),
                'uniform_surrogate_prediction':select(surrogate),
                'observed_response':last['response'],
                'uniform_exact_model_correct':select(uniform_exact)==last['response'],
                'uniform_surrogate_correct':select(surrogate)==last['response']}
            results.append(record);stream.write(canonical(record)+'\n');stream.flush();os.fsync(stream.fileno())
            if len(results)%10==0:print('Ceiling diagnostic:',len(results),'/',a.expected,flush=True)
    result={'n':len(results),'final_interventions_goal_independent':sum(x['distinct_goal_conditioned_responses']==1 for x in results),
            'distinct_goal_conditioned_response_counts':dict(collections.Counter(str(x['distinct_goal_conditioned_responses']) for x in results)),
            'legal_direction_counts':dict(collections.Counter(str(x['legal_source_directions']) for x in results)),
            'uniform_exact_model_correct':sum(x['uniform_exact_model_correct'] for x in results),
            'uniform_surrogate_correct':sum(x['uniform_surrogate_correct'] for x in results),
            'source_reconstruction_mismatches':0,
            'scope':'Post-hoc reference on final alternatives; exact reference knows Jevon model and uses a uniform goal prior plus current map, position, intervention and public-action resistance. Position itself reflects interaction history.'}
    (out/'SUMMARY.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True),flush=True)

if __name__=='__main__':main()
