"""Independently verify gate journal ordering, posterior, policy and source."""
import collections
import json
import sys
from pathlib import Path
import numpy as np
from exact_observer import ExactSwitchObserver,NAMES,DIRECTIONS,next_resistance,canonical
from probe_design import expected_information
from pulse_gate import sha

DELTAS={'north':(-1,0),'east':(0,1),'south':(1,0),'west':(0,-1)}


def audit(folder):
    folder=Path(folder);events=collections.defaultdict(list);counts=collections.Counter()
    previous='0'*64;run_config=None
    with (folder/'journal.jsonl').open() as f:
        for seq,line in enumerate(f,1):
            e=json.loads(line);claimed=e.pop('hash')
            if e['seq']!=seq or e['previous']!=previous or sha(e)!=claimed:raise ValueError('journal sequence or digest mismatch')
            previous=claimed;counts[e['kind']]+=1
            if e['kind']=='run_config':run_config=e['data']
            if e['case_id'] is not None:events[e['case_id']].append(e)
    if run_config is None:raise ValueError('missing run config')
    completed=[];rejected=0
    for cid,records in events.items():
        kinds=[x['kind'] for x in records]
        if kinds==['attempt','public_layout_rejection']:
            rejected+=1;continue
        expected=['attempt','source_commitment','public_model_diagnostic']+[k for _ in range(26) for k in ('forecast_lock','source_response')]+['source_reveal','completed']
        if kinds!=expected:raise ValueError('incomplete or reordered case '+cid)
        public=records[1]['data'];private=records[-2]['data']['private'];truth_trace=records[-2]['data']['source_trace']
        if sha(private)!=public['commitment'] or private['case_id']!=cid or len(truth_trace)!=26:
            raise ValueError('invalid source commitment')
        posterior=ExactSwitchObserver(None);prev_action=None;resistance=0;position=public['start'];hypotheses=[]
        for t in range(26):
            lock=records[3+2*t]['data'];answer=records[4+2*t]['data'];v=lock['payload']
            if sha(v)!=lock['sha256'] or answer['lock_sha256']!=lock['sha256'] or v['turn']!=t or answer['turn']!=t:
                raise ValueError('forecast/source order mismatch')
            if any('"%s"'%secret in canonical(v) for secret in ('goal_before','goal_after','rupture_turn','salt')):
                raise ValueError('private truth entered forecast')
            prior=posterior.prior(t)
            if not np.allclose(prior,[v['goal_probabilities'][g] for g in NAMES],atol=1e-12,rtol=0):raise ValueError('posterior mismatch')
            if v['hypothesis']!=NAMES[int(np.argmax(prior))]:raise ValueError('hypothesis mismatch')
            choices=v['all_action_information']
            for option in choices:
                if option['resistance_from_actions']!=next_resistance(resistance,prev_action,option['action']):raise ValueError('resistance calculation mismatch')
                if abs(option['expected_information']-expected_information(prior,option['responses_for_hypothetical_goals']))>1e-10:
                    raise ValueError('information gain mismatch')
            best=sorted(choices,key=lambda x:(-x['expected_information'],x['action']))[0]
            if best['action']!=v['action'] or best['responses_for_hypothetical_goals']!=v['responses_for_hypothetical_goals']:
                raise ValueError('probe selection mismatch')
            r=best['resistance_from_actions'];action=best['action'];index=int(action[5:]);response=answer['response']
            expected_probs={a:sum(float(prior[i]) for i,x in enumerate(best['responses_for_hypothetical_goals']) if x==a) for a in DIRECTIONS}
            if any(abs(expected_probs[a]-v['response_probabilities'][a])>1e-12 for a in DIRECTIONS):raise ValueError('response prediction mismatch')
            if answer['before']!=position or answer['after_intervention']!=public['probe_layout']['checkpoints'][index]:raise ValueError('source did not receive selected pulse')
            dx,dy=DELTAS[response];after=answer['after_intervention']
            if answer['after']!=[after[0]+dx,after[1]+dy] or response not in answer['legal_actions']:
                raise ValueError('source response did not produce the recorded legal move')
            goal=private['goal_before'] if t<private['rupture_turn'] else private['goal_after']
            if best['responses_for_hypothetical_goals'][goal]!=response or truth_trace[t]['resistance']!=r or truth_trace[t]['wrapper_choice']!=response:
                raise ValueError('real-source reconstruction mismatch')
            posterior.observe(t,{g:best['responses_for_hypothetical_goals'][i] for i,g in enumerate(NAMES)},response)
            hypotheses.append(v['hypothesis']);position=answer['after'];prev_action=action;resistance=r
        goal='G%d'%private['goal_after'];r=private['rupture_turn']
        def recovered(window):
            for j in range(1,window):
                if hypotheses[r+j-1]==goal and hypotheses[r+j]==goal:return j+1
            return None
        score=records[-1]['data']
        if score['recovered_within_14']!=recovered(14) or score['recovered_within_9']!=recovered(9):raise ValueError('recovery score mismatch')
        completed.append(score)
    summary=json.loads((folder/'SUMMARY.json').read_text())
    n=len(completed);rec9=sum(s['recovered_within_9'] is not None for s in completed)
    rec14=sum(s['recovered_within_14'] is not None for s in completed)
    distinct=sum(s['distinct_low_resistance_signatures']==8 for s in completed)
    if (n!=run_config['target_completed'] or summary['n']!=n or summary['recovered_within_9']!=rec9 or
        summary['recovered_within_14']!=rec14 or summary['all_eight_distinct_signatures']!=distinct or
        summary['public_layout_rejections']!=rejected or summary['journal_head_sha256']!=previous):raise ValueError('summary mismatch')
    if n==48 and summary['gate_pass']!=(rec14>=41 and distinct>=41):raise ValueError('gate mismatch')
    return {'status':'PASS','sessions':n,'rejected_public_layouts':rejected,'source_responses_checked':26*n,
            'recovered_9':rec9,'recovered_14':rec14,'all_eight_signatures_distinct':distinct,
            'journal_head_sha256':previous,'limitation':'Local consistency checks, not independent clock or external mind evidence.'}

if __name__=='__main__':print(json.dumps(audit(sys.argv[1]),indent=2,sort_keys=True))
