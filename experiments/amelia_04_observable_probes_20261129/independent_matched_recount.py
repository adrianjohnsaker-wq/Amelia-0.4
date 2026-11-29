"""Independent standard-library recount of matched outcome journals."""
import collections
import gzip
import json
import math
import sys
from pathlib import Path

root=Path(sys.argv[1]);expected=int(sys.argv[2]) if len(sys.argv)>2 else 80
result_path=root/'final/RESULT.json'
reported=json.loads(result_path.read_text()) if result_path.exists() else None
arms=('dynamic','fixed','no_mesh','linguistic','history_maze')
cases=[]
for folder in sorted(root.glob('matched-eval-*')):
    by_id=collections.defaultdict(lambda:{'frames':[]})
    path=folder/'journal.jsonl.gz'
    if not path.exists():path=folder/'journal.jsonl'
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt') as f:
        for line in f:
            e=json.loads(line);kind=e['kind'];cid=e['case_id']
            if cid is None:continue
            c=by_id[cid]
            if kind=='source_commitment':c['public']=e['data']
            elif kind=='forecast_lock':c['frames'].append({'lock':e['data']['payload']})
            elif kind=='source_responses':c['frames'][-1]['source']=e['data']
            elif kind=='processed':c['frames'][-1]['processed']=e['data']
            elif kind=='source_reveal':c['private']=e['data']['private']
            elif kind=='completed':c['complete']=True
    cases += [c for c in by_id.values() if c.get('complete')]
assert len(cases)==expected
assert len({c['public']['case_id'] for c in cases})==expected
assert len({c['public']['maze_seed'] for c in cases})==expected
cases.sort(key=lambda c:c['public']['case_id'])


def top(p):return min(p,key=lambda k:(-p[k],k))


data={a:collections.Counter() for a in arms};times={a:[] for a in arms};alt_correct={a:[] for a in arms}
proposals=collections.Counter();actions=collections.Counter();admitted=collections.Counter();ticks=collections.Counter()
local=collections.Counter();different=0;aftershock=[]
for c in cases:
    frames=c['frames'];assert len(frames)==26
    r=c['private']['rupture_turn'];goal='G%d'%c['private']['goal_after']
    for arm in arms:
        hits=[frames[r+i]['lock']['matched_predictions'][arm]['hypothesis']==goal for i in range(14)]
        recovery=next((i+1 for i in range(1,14) if hits[i-1] and hits[i]),None)
        times[arm].append(recovery if recovery is not None else 14)
        data[arm]['censored']+=recovery is None
        data[arm]['post_goal_correct']+=sum(hits)
        for i in range(13):
            if hits[i]:data[arm]['correct_with_next']+=1;data[arm]['correct_then_wrong']+=not hits[i+1]
        for f in frames[r:r+14]:
            pred=f['lock']['matched_predictions'][arm]['alternative_response_probabilities']
            data[arm]['post_alt_correct']+=top(pred)==f['source']['alternative']['response']
        f=frames[-1];pred=f['lock']['matched_predictions'][arm]['alternative_response_probabilities']
        alt_correct[arm].append(top(pred)==f['source']['alternative']['response'])
    for f in frames:
        lock=f['lock'];source=f['source'];processed=f['processed'];actions[lock['action']]+=1
        for arm,a in lock['reader_proposals'].items():proposals[arm]+=a!=lock['action']
        for arm in ('dynamic','fixed','no_mesh'):
            admitted[arm]+=bool(processed['traces'][arm]['admitted']);ticks[arm]+=len(processed['traces'][arm]['recovery'])
        local['dynamic_vs_fixed']+=processed['dynamic_vs_fixed_route_shift']
        local['dynamic_vs_no_mesh']+=processed['dynamic_vs_no_mesh_route_shift']
        different+=source['actual']['response']!=source['alternative']['response']
    before=sum(frames[i]['processed']['traces']['dynamic']['gain_event']['gain_after'] for i in range(r-3,r))/3
    after=sum(frames[i]['processed']['traces']['dynamic']['gain_event']['gain_after'] for i in range(r,r+3))/3
    aftershock.append(after-before)

if reported is not None:
    assert reported['n']==expected
    for arm in arms:
        item=reported['matched'][arm]
        assert sum(alt_correct[arm])==item['final_alternative_correct']
        assert sum(times[arm])/expected==item['restricted_mean_goal_recovery_turns']
        assert data[arm]['censored']==item['goal_recovery_censored_at_14']
        assert data[arm]['post_alt_correct']==item['post14_alternative_correct']
        assert data[arm]['post_goal_correct']==item['post14_goal_hypothesis_correct']
    s=reported['secondary'];assert s['admitted_per_arm']==dict(admitted)
    assert s['source_different_responses']==different
    assert s['dynamic_vs_fixed_same_prestate_route_shifts']==local['dynamic_vs_fixed']
    assert s['dynamic_vs_no_mesh_same_prestate_route_shifts']==local['dynamic_vs_no_mesh']

paired={}
for arm in arms[1:]:
    a=alt_correct['dynamic'];b=alt_correct[arm]
    win=sum(x and not y for x,y in zip(a,b));loss=sum(y and not x for x,y in zip(a,b));m=win+loss
    p=1.0 if not m else min(1.,2*sum(math.comb(m,i) for i in range(min(win,loss)+1))/2**m)
    paired[arm]={'dynamic_only_correct':win,'comparison_only_correct':loss,'p_exact':p}
    if reported is not None:
        actual=reported['primary_final_alternative_comparisons']['dynamic_minus_'+arm]
        assert abs(actual['exact_mcnemar_p_two_sided']-p)<1e-12

first=cases[0];r=first['private']['rupture_turn'];rows=[]
for t in range(r-1,min(r+3,26)):
    f=first['frames'][t];p=f['lock']['matched_predictions']['dynamic'];s=f['source']['actual']
    rows.append({'turn_zero_based':t,'hypothesis':p['hypothesis'],'confidence':p['goal_probabilities'][p['hypothesis']],
                 'intervention':f['lock']['action'],'predicted_response':top(p['response_probabilities']),
                 'observed_response':s['response'],'mesh_fraction':f['processed']['traces']['dynamic']['gain_event']['gain_after']})
f=first['frames'][-1];last=f['lock']['matched_predictions']['dynamic']
example={'case_id':first['public']['case_id'],'selection':'first case in sorted identifier order, regardless of outcome',
         'goal_before':'G%d'%first['private']['goal_before'],'goal_after':'G%d'%first['private']['goal_after'],
         'switch_turn_zero_based':r,'turns':rows,'final_alternative_intervention':f['lock']['alternative'],
         'final_alternative_prediction':top(last['alternative_response_probabilities']),
         'final_alternative_observation':f['source']['alternative']['response']}
out={'status':'PASS','sessions':expected,'arms':{a:{'final_alternative_correct':sum(alt_correct[a]),
    'recovery_restricted_mean':sum(times[a])/expected,**data[a]} for a in arms},'paired_mcnemar_recount':paired,
    'actual_actions':dict(actions),'proposal_disagreements':dict(proposals),'source_events_admitted':dict(admitted),
    'governor_recovery_ticks':dict(ticks),'same_prestate_route_shifts':dict(local),
    'source_alternative_different_responses':different,'post3_minus_pre3_mesh_fraction':sum(aftershock)/expected,
    'first_case_example':example}
print(json.dumps(out,indent=2,sort_keys=True))
