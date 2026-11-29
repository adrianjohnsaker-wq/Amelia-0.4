"""Combine audited matched batches and compute session-paired comparisons."""
import argparse
import collections
import hashlib
import json
import math
import random
from pathlib import Path
from audit_matched import audit
from matched_models import MATCHED


def choice(p):return min(p,key=lambda k:(-p[k],k))


def load_cases(folder):
    cases=collections.defaultdict(lambda:{'frames':[]})
    with (folder/'journal.jsonl').open() as f:
        for line in f:
            e=json.loads(line);cid=e['case_id'];kind=e['kind']
            if cid is None:continue
            c=cases[cid]
            if kind=='source_commitment':c['public']=e['data']
            elif kind=='forecast_lock':c['frames'].append({'lock':e['data']['payload']})
            elif kind=='source_responses':c['frames'][-1]['source']=e['data']
            elif kind=='processed':c['frames'][-1]['processed']=e['data']
            elif kind=='source_reveal':c['private']=e['data']['private']
            elif kind=='completed':c['complete']=True
    return [c for _,c in sorted(cases.items()) if c.get('complete')]


def bootstrap(values,seed,n=5000):
    r=random.Random(seed);m=len(values)
    samples=sorted(sum(values[r.randrange(m)] for _ in range(m))/m for _ in range(n))
    return [samples[int(.025*(n-1))],samples[int(.975*(n-1))]]


def paired_binary(a,b,seed):
    n=len(a);wins=sum(x and not y for x,y in zip(a,b));losses=sum(y and not x for x,y in zip(a,b))
    discordant=wins+losses
    p=1.0 if not discordant else min(1.0,2*sum(math.comb(discordant,k) for k in range(min(wins,losses)+1))/2**discordant)
    difference=[int(x)-int(y) for x,y in zip(a,b)]
    return {'difference':sum(difference)/n,'paired_session_bootstrap_95_ci':bootstrap(difference,seed),
            'dynamic_only_correct':wins,'comparison_only_correct':losses,'exact_mcnemar_p_two_sided':p}


def recovery(c,arm):
    r=c['private']['rupture_turn'];goal='G%d'%c['private']['goal_after'];frames=c['frames']
    for j in range(1,14):
        if all(frames[r+k]['lock']['matched_predictions'][arm]['hypothesis']==goal for k in (j-1,j)):
            return j+1,False
    return 14,True


def analyse(cases):
    n=len(cases);out={'n':n,'matched':{},'primary_final_alternative_comparisons':{},'secondary':{}}
    final_correct={};recovery_times={};recovery_censored={};post_session={}
    for arm in MATCHED:
        finals=[];times=[];censored=0;post9=post_total=pre9=pre_total=0;post_means=[]
        correct_goal_turns=goal_total=correct_then_wrong=correct_with_next=0
        final_logloss=[];final_brier=[]
        for c in cases:
            r=c['private']['rupture_turn'];frames=c['frames'];t,cs=recovery(c,arm)
            times.append(t);censored+=int(cs)
            f=frames[-1];pred=f['lock']['matched_predictions'][arm]
            finals.append(choice(pred['alternative_response_probabilities'])==f['source']['alternative']['response'])
            actual_alt=f['source']['alternative']['response'];dist=pred['alternative_response_probabilities']
            final_logloss.append(-math.log(max(dist[actual_alt],1e-12)))
            final_brier.append(sum((p-int(a==actual_alt))**2 for a,p in dist.items()))
            one=[]
            truth='G%d'%c['private']['goal_after']
            for j,f in enumerate(frames[r:r+14]):
                pred=f['lock']['matched_predictions'][arm]
                correct=choice(pred['alternative_response_probabilities'])==f['source']['alternative']['response']
                post9+=int(correct);post_total+=1;one.append(int(correct))
                goal_correct=pred['hypothesis']==truth
                correct_goal_turns+=int(goal_correct);goal_total+=1
                if goal_correct and j<13:
                    correct_with_next+=1
                    correct_then_wrong+=int(frames[r+j+1]['lock']['matched_predictions'][arm]['hypothesis']!=truth)
            post_means.append(sum(one)/len(one))
            for f in frames[:r]:
                pred=f['lock']['matched_predictions'][arm]
                pre9+=choice(pred['response_probabilities'])==f['source']['actual']['response'];pre_total+=1
        final_correct[arm]=finals;recovery_times[arm]=times;recovery_censored[arm]=censored;post_session[arm]=post_means
        out['matched'][arm]={'final_alternative_correct':sum(finals),'final_alternative_total':n,
            'restricted_mean_goal_recovery_turns':sum(times)/n,'goal_recovery_censored_at_14':censored,
            'post14_alternative_correct':post9,'post14_alternative_total':post_total,
            'pre_switch_actual_correct':pre9,'pre_switch_actual_total':pre_total,
            'post14_goal_hypothesis_correct':correct_goal_turns,'post14_goal_hypothesis_total':goal_total,
            'correct_goal_hypothesis_with_next_forecast':correct_with_next,
            'correct_goal_then_wrong_next_forecast':correct_then_wrong,
            'mean_final_alternative_log_loss':sum(final_logloss)/n,
            'mean_final_alternative_brier_score':sum(final_brier)/n}
    comparisons=('fixed','no_mesh','linguistic','history_maze')
    for i,arm in enumerate(comparisons):
        out['primary_final_alternative_comparisons']['dynamic_minus_'+arm]=paired_binary(final_correct['dynamic'],final_correct[arm],17100+i)
    keys=list(out['primary_final_alternative_comparisons'])
    keys.sort(key=lambda k:out['primary_final_alternative_comparisons'][k]['exact_mcnemar_p_two_sided'])
    previous=0
    for rank,key in enumerate(keys):
        raw=out['primary_final_alternative_comparisons'][key]['exact_mcnemar_p_two_sided']
        previous=max(previous,min(1.,(len(keys)-rank)*raw))
        out['primary_final_alternative_comparisons'][key]['holm_adjusted_p_two_sided']=previous
    proposals=collections.Counter();proposal_cases=collections.Counter();actions=collections.Counter()
    admitted=collections.Counter();recoveries=collections.Counter();gains=[];surprises=[];gain_difference=[];surprise_difference=[]
    local_fixed=local_nomesh=alt_available=alt_divergent=final_divergent=0
    for c in cases:
        r=c['private']['rupture_turn'];frames=c['frames'];changed=set()
        for f in frames:
            lock=f['lock'];source=f['source'];process=f['processed'];actions[lock['action']]+=1
            for arm in MATCHED:
                if lock['reader_proposals'][arm]!=lock['action']:
                    proposals[arm]+=1;changed.add(arm)
            for arm in ('dynamic','fixed','no_mesh'):
                trace=process['traces'][arm];admitted[arm]+=int(trace['admitted']);recoveries[arm]+=len(trace['recovery'])
            gain=process['traces']['dynamic']['gain_event'];gains.append(gain['gain_after']);surprises.append(gain['surprise'])
            local_fixed+=int(process['dynamic_vs_fixed_route_shift']);local_nomesh+=int(process['dynamic_vs_no_mesh_route_shift'])
            alt_available+=1
            different=source['actual']['response']!=source['alternative']['response'];alt_divergent+=int(different)
            if lock['turn']==25:final_divergent+=int(different)
        for arm in changed:proposal_cases[arm]+=1
        def delta(field):
            return (sum(frames[i]['processed']['traces']['dynamic']['gain_event'][field] for i in range(r,r+3))/3-
                    sum(frames[i]['processed']['traces']['dynamic']['gain_event'][field] for i in range(r-3,r))/3)
        gain_difference.append(delta('gain_after'));surprise_difference.append(delta('surprise'))
    out['secondary']={'source_events_offered_per_numogram_arm':26*n,'admitted_per_arm':dict(admitted),
        'governor_recovery_ticks_per_arm':dict(recoveries),'actual_selected_actions':dict(actions),
        'proposal_disagreements_vs_dynamic':dict(proposals),'sessions_with_proposal_disagreement':dict(proposal_cases),
        'source_paired_interventions':alt_available,'source_different_responses':alt_divergent,
        'source_final_different_responses':final_divergent,
        'dynamic_vs_fixed_same_prestate_route_shifts':local_fixed,'dynamic_vs_no_mesh_same_prestate_route_shifts':local_nomesh,
        'mean_dynamic_mesh_fraction':sum(gains)/len(gains),'mean_response_surprise':sum(surprises)/len(surprises),
        'post3_minus_pre3_mesh_fraction':{'mean':sum(gain_difference)/n,'paired_session_bootstrap_95_ci':bootstrap(gain_difference,17201)},
        'post3_minus_pre3_surprise':{'mean':sum(surprise_difference)/n,'paired_session_bootstrap_95_ci':bootstrap(surprise_difference,17202)},
        'note':'Proposals are evaluated on the shared Amelia history; separate active-policy outcomes were not run.'}
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('--shards',nargs='+',required=True);p.add_argument('--out',required=True)
    p.add_argument('--expected',type=int,default=80);a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    cases=[];heads={};frozen=None;manifest=None;ids=set();seeds=set()
    for folder in map(Path,a.shards):
        checked=audit(folder);h=hashlib.sha256((folder/'fitted_readers.json').read_bytes()).hexdigest()
        if frozen is None:frozen=h
        if frozen!=h:raise ValueError('different frozen readers across batches')
        this_manifest=(checked['source_model_sha256'],checked['files_sha256'],checked['github_sha'])
        if manifest is None:manifest=this_manifest
        if manifest!=this_manifest:raise ValueError('different code or source model across batches')
        chunk=load_cases(folder)
        if len(chunk)!=checked['completed']:raise ValueError('audit count mismatch')
        for c in chunk:
            cid=c['public']['case_id'];seed=c['public']['maze_seed']
            if cid in ids or seed in seeds:raise ValueError('duplicate case or seed')
            ids.add(cid);seeds.add(seed)
        heads[folder.name]=checked['journal_head_sha256'];cases.extend(chunk)
    if len(cases)!=a.expected:raise ValueError('wrong number of independent evaluation cases')
    result=analyse(cases);result.update({'status':'complete','fitted_sha256':frozen,'journal_heads':heads,
        'scope':'Known engineered Jevon source; shared interaction histories; Amelia 0.4 research port, not tablet.'})
    (out/'RESULT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True),flush=True)

if __name__=='__main__':main()
