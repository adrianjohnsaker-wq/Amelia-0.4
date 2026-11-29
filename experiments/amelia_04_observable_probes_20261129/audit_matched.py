"""Audit shared histories, prospective locks, interventions, and receiver admission."""
import collections
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from pulse_gate import sha
from exact_observer import NAMES,next_resistance,canonical
from matched_models import MATCHED,MazeModel,eligible_actions
from adaptive_mesh import SurpriseGain
from probe_policy import pick_action

DELTA={'north':(-1,0),'east':(0,1),'south':(1,0),'west':(0,-1)}


def audit(folder):
    folder=Path(folder);events=collections.defaultdict(list);previous='0'*64;counts=collections.Counter();config=None
    with (folder/'journal.jsonl').open() as f:
        for seq,line in enumerate(f,1):
            e=json.loads(line);claimed=e.pop('hash')
            if e['seq']!=seq or e['previous']!=previous or sha(e)!=claimed:raise ValueError('journal sequence or digest mismatch')
            previous=claimed;counts[e['kind']]+=1
            if e['kind']=='run_config':config=e['data']
            if e['case_id'] is not None:events[e['case_id']].append(e)
    if config is None or hashlib.sha256((folder/'fitted_readers.json').read_bytes()).hexdigest()!=config['fitted_sha256']:
        raise ValueError('frozen fitted reader mismatch')
    completed=[];rejected=0
    for cid,rec in events.items():
        kinds=[e['kind'] for e in rec]
        if kinds==['attempt','public_layout_rejection']:rejected+=1;continue
        expected=['attempt','source_commitment','matched_initial_state']+[k for _ in range(26) for k in ('forecast_lock','source_responses','processed')]+['source_reveal','completed']
        if kinds!=expected:raise ValueError('incomplete or reordered session '+cid)
        public=rec[1]['data'];initial=rec[2]['data']['sha256_by_arm'];reveal=rec[-2]['data'];private=reveal['private']
        if len(set(initial.values()))!=1 or sha(private)!=public['commitment'] or private['case_id']!=cid:
            raise ValueError('initial process mismatch or source commitment invalid')
        if len(reveal['source_trace'])!=26 or len(reveal['alternative_source_trace'])!=26:raise ValueError('source trace incomplete')
        model=MazeModel(public['rows'],public['candidates']);position=tuple(public['start']);history=[];gain=SurpriseGain()
        previous_action=None;resistance=0
        for t in range(26):
            lock=rec[3+3*t]['data'];source=rec[4+3*t]['data'];processed=rec[5+3*t]['data'];v=lock['payload']
            if (sha(v)!=lock['sha256'] or source['lock_sha256']!=lock['sha256'] or source['turn']!=t or
                v['turn']!=t or v['history_sha256']!=sha(history)):
                raise ValueError('history, forecast or source lock mismatch')
            if any('"%s"'%x in canonical(v) for x in ('goal_before','goal_after','rupture_turn','salt')):
                raise ValueError('hidden truth entered forecast')
            allowed=eligible_actions(model,public,position);actual=source['actual'];alt=source['alternative']
            if v['action'] not in allowed or v['alternative'] not in allowed or v['action']==v['alternative']:
                raise ValueError('invalid source interventions')
            alternatives=[a for a in allowed if a!=v['action']]
            if v['alternative']!=alternatives[(public['maze_seed']+t)%len(alternatives)]:raise ValueError('alternative was not precommitted by schedule')
            if actual['before']!=list(position) or alt['before']!=list(position):raise ValueError('alternative source did not branch from same position')
            for label,obs in [('actual',actual),('alternative',alt)]:
                a=v['action'] if label=='actual' else v['alternative']
                if obs['intervention']!=a:raise ValueError('source action mismatch')
                after=list(public['probe_layout']['checkpoints'][int(a[5:])]) if a.startswith('pulse') else list(model.move(position,a))
                if obs['after_intervention']!=after or obs['response'] not in obs['legal_actions']:
                    raise ValueError('source did not execute selected intervention')
                dr,dc=DELTA[obs['response']]
                if obs['after']!=[after[0]+dr,after[1]+dc]:raise ValueError('source move mismatch')
                source_record=reveal['source_trace'][t] if label=='actual' else reveal['alternative_source_trace'][t]
                ranked=sorted(source_record['model_probabilities'],key=lambda x:(-source_record['model_probabilities'][x],x))
                r=next_resistance(resistance,previous_action,a)
                if source_record['resistance']!=r or source_record['wrapper_choice']!=obs['response'] or ranked[1 if r>=2 else 0]!=obs['response']:
                    raise ValueError('source wrapper trace mismatch')
            for arm in MATCHED:
                prediction=v['matched_predictions'][arm]
                for name in ('goal_probabilities','response_probabilities','alternative_response_probabilities'):
                    vals=list(prediction[name].values())
                    if any(not 0<=x<=1 for x in vals) or abs(sum(vals)-1)>1e-7:raise ValueError('invalid matched forecast')
                top=min(prediction['goal_probabilities'],key=lambda g:(-prediction['goal_probabilities'][g],g))
                if prediction['hypothesis']!=top:raise ValueError('interpretation does not match goal distribution')
                info=v['proposal_scores'][arm]['expected_information'];details=v['proposal_scores'][arm]
                mode='amelia' if arm in ('dynamic','fixed','no_mesh') else ('linguistic' if arm=='linguistic' else 'history')
                selected,_=pick_action(info,{a for a in allowed if a.startswith('pulse')},
                    [prediction['goal_probabilities'][g] for g in NAMES],details['zone_tension'],mode)
                if selected!=v['reader_proposals'][arm]:raise ValueError('proposal policy mismatch')
            if v['action']!=v['reader_proposals']['dynamic'] or abs(v['dynamic_gain_before']-gain.value)>1e-12:
                raise ValueError('actual action or dynamic gain mismatch')
            g=gain.update(v['matched_predictions']['dynamic']['response_probabilities'][actual['response']])
            for arm in ('dynamic','fixed','no_mesh'):
                trace=processed['traces'][arm]
                if not trace['admitted'] or trace['transition']['queue_length']!=0:
                    raise ValueError('source event was not fully admitted')
                if trace['text']!='Intervention %s. Source response %s.'%(v['action'],actual['response']):
                    raise ValueError('different source history reached a Numogram arm')
                expected_p=v['matched_predictions'][arm]['response_probabilities'][actual['response']]
                if abs(trace['gain_event']['probability_before_response']-expected_p)>1e-12:
                    raise ValueError('receiver used an uncommitted prediction')
            if abs(processed['traces']['dynamic']['gain_event']['gain_after']-g['gain_after'])>1e-12:
                raise ValueError('surprise-gated gain mismatch')
            target=processed['traces']['dynamic']['transition']['to_zone']
            if processed['dynamic_vs_fixed_route_shift']!=(target!=processed['local_fixed']['transition']['to_zone']) or processed['dynamic_vs_no_mesh_route_shift']!=(target!=processed['local_no_mesh']['transition']['to_zone']):
                raise ValueError('local counterfactual route mismatch')
            resistance=next_resistance(resistance,previous_action,v['action']);previous_action=v['action']
            history.append(actual);position=tuple(actual['after'])
        completed.append(cid)
    status=json.loads((folder/'STATUS.json').read_text())
    if status['n']!=len(completed) or status['n']!=config['target_completed'] or status['public_layout_rejections']!=rejected or status['journal_head_sha256']!=previous:
        raise ValueError('status mismatch')
    return {'status':'PASS','completed':len(completed),'public_layout_rejections':rejected,
            'matched_turns_checked':26*len(completed),'source_interventions_checked':52*len(completed),
            'journal_head_sha256':previous,'fitted_sha256':config['fitted_sha256'],
            'source_model_sha256':config['source_model_sha256'],'files_sha256':config['files_sha256'],
            'github_sha':config.get('github_sha'),
            'limitation':'Local ordering and consistency, not an external timestamp or proof of an independent mind.'}

if __name__=='__main__':print(json.dumps(audit(sys.argv[1]),indent=2,sort_keys=True))
