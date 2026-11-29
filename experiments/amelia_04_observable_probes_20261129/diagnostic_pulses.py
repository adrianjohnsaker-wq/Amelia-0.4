"""Prospective preflight only: exact observer of checkpoint-pulse simulator.

The simulator uses the actual pinned Jevon checkpoint to compute candidate-goal
responses, but precomputes them in one process; it is not the independent live
source or a comparative Amelia result. All generated truth is revealed only
for scoring after the 26 forecasts are saved.
"""
import argparse
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
from exact_observer import JevonLikelihood, ExactSwitchObserver, NAMES, next_resistance, top_goal, canonical
from probe_design import observable_board, expected_information


def make_public(seed, limit):
    return observable_board(seed,limit)


def case(seed, limit, oracle):
    public=make_public(seed,limit)
    oracle.reset(public)
    pulse_positions=public['probe_layout']['checkpoints']
    table=[oracle.ranked(pos) for pos in pulse_positions]
    # Compute conditional source policies for every goal before sampling truth.
    before=secrets.randbelow(8)
    after_options=[i for i in range(8) if i != before]
    private={'goal_before':before,'goal_after':after_options[secrets.randbelow(len(after_options))],
             'rupture_turn':7+secrets.randbelow(5),'salt':secrets.token_hex(32)}
    commitment=hashlib.sha256(canonical(private).encode()).hexdigest()
    reader=ExactSwitchObserver(public['switch_groups'])
    previous,resistance=None,0
    rows=[]
    for t in range(26):
        prior=reader.prior(t)
        choices=[]
        for i, ranks in enumerate(table):
            action='pulse%d'%i
            new_resistance=next_resistance(resistance,previous,action)
            responses=[ranks[g][1 if new_resistance>=2 else 0] for g in NAMES]
            choices.append((expected_information(prior,responses),action,responses,new_resistance))
        selected=sorted(choices,key=lambda x:(-x[0],x[1]))[0]
        info,action,per_goal,resistance=selected
        prior_map={g:float(prior[i]) for i,g in enumerate(NAMES)}
        lock={'turn':t,'hypothesis':top_goal(prior),'goal_probabilities':prior_map,
              'action':action,'expected_information':info,'response_by_goal':per_goal}
        lock_hash=hashlib.sha256(canonical(lock).encode()).hexdigest()
        actual_goal=private['goal_before'] if t < private['rupture_turn'] else private['goal_after']
        response=per_goal[actual_goal]
        reader.observe(t,{g:per_goal[i] for i,g in enumerate(NAMES)},response)
        rows.append({'lock_sha256':lock_hash,'lock':lock,'response':response})
        previous=action
    r=private['rupture_turn']; desired='G%d'%private['goal_after']
    def recovery(window):
        for i in range(1,window):
            if rows[r+i-1]['lock']['hypothesis']==desired and rows[r+i]['lock']['hypothesis']==desired:
                return i+1
        return None
    signatures={g:tuple(ranks[g][0] for ranks in table) for g in NAMES}
    return {'public':public,'commitment':commitment,'frames':rows,'private':private,
            'score':{'recovered_within_9':recovery(9), 'recovered_within_14':recovery(14),
                     'distinct_low_resistance_jevon_signatures':len(set(signatures.values())),
                     'probe_count':len(table)}}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--n',type=int,default=4);p.add_argument('--offset',type=int,default=0)
    p.add_argument('--max-probes',type=int,default=12);p.add_argument('--out',required=True)
    a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    oracle=JevonLikelihood();scores=[]
    with (out/'cases.jsonl').open('w') as f:
        for i in range(a.n):
            data=case(940000000+a.offset+i,a.max_probes,oracle)
            s=data['score'];scores.append(s)
            f.write(canonical(data)+'\n');f.flush();os.fsync(f.fileno())
            print('Pulse diagnostic',len(scores),'/',a.n,'recovered14',sum(x['recovered_within_14'] is not None for x in scores),flush=True)
    result={'n':len(scores),'source':'actual Jevon response table, goal-independent geometry-selected relocation pulses; single-process diagnostic simulation',
            'recover_9':sum(s['recovered_within_9'] is not None for s in scores),
            'recover_14':sum(s['recovered_within_14'] is not None for s in scores),
            'all_eight_distinct_signatures':sum(s['distinct_low_resistance_jevon_signatures']==8 for s in scores),
            'gate_85_percent':sum(s['recovered_within_14'] is not None for s in scores)/len(scores)>=.85 if a.n>=48 else None,
            'jevon_batches':oracle.calls,'max_probes':a.max_probes,
            'limits':['Diagnostic uses oracle access and precomputed source responses in one process.',
                      'It does not test a live two-way source or a predictive benefit from Amelia.']}
    (out/'SUMMARY.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True),flush=True)

if __name__=='__main__': main()
