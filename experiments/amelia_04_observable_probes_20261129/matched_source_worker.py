"""Real Jevon source with shared-history and matched alternative interventions."""
import hashlib
import json
import secrets
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
JEVON=REPO/'experiments/jevon_interface_20261129'
sys.path[:0]=[str(HERE),str(JEVON),str(JEVON/'third_party/jevon')]
from envs.maze import MazeState
from jevon.inference import maze_state_sample
from jevon_adapter import load_runner
from probe_design import observable_board
import torch


def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def send(x):print(canonical(x),flush=True)


def main():
    runner=load_runner(JEVON/'third_party/jevon/runs/jevon-final')
    public=private=state=None;turn=resistance=0;previous=None;trace=[];alternative_trace=[]
    send({'ok':True,'ready':True})
    for line in sys.stdin:
        try:
            q=json.loads(line);op=q['op']
            if op=='init':
                if state is not None:raise ValueError('finish or abandon previous case')
                seed=int(q['maze_seed']);case_id=q['case_id'];limit=int(q['max_probes'])
                public=observable_board(seed,limit)
                before=secrets.randbelow(8);after=[i for i in range(8) if i!=before]
                private={'case_id':case_id,'goal_before':before,'goal_after':after[secrets.randbelow(7)],
                         'rupture_turn':7+secrets.randbelow(5),'salt':secrets.token_hex(32)}
                walls=frozenset((r,c) for r,row in enumerate(public['rows']) for c,x in enumerate(row) if x=='#')
                state=MazeState(len(public['rows']),walls,tuple(public['start']),tuple(public['candidates']['G%d'%before]),
                                'tree',seed,visited={tuple(public['start'])})
                runner.reset_cache();turn=resistance=0;previous=None;trace=[];alternative_trace=[]
                send({'ok':True,'case_id':case_id,'commitment':digest(private),**public})
            elif op=='step':
                lock=q.get('lock_sha256')
                if (state is None or q['turn']!=turn or not isinstance(lock,str) or len(lock)!=64 or
                    any(x not in '0123456789abcdef' for x in lock)):
                    raise ValueError('invalid source case, turn, or lock')
                action=q['action'];alternative=q['alternative']
                if action==alternative:raise ValueError('alternative intervention must differ')
                goal=private['goal_before'] if turn<private['rupture_turn'] else private['goal_after']
                state.goal=tuple(public['candidates']['G%d'%goal]);all_goals=set(map(tuple,public['candidates'].values()))
                # Both actions branch from the exact same source state; the
                # alternative must not inherit the actual intervention.
                initial_state=state.clone()
                work=[]
                for label,act,shadow in (('actual',action,False),('alternative',alternative,True)):
                    s=initial_state.clone()
                    old=list(s.position)
                    if act.startswith('pulse') and act[5:].isdigit():
                        index=int(act[5:]);points=public['probe_layout']['checkpoints']
                        if not 0<=index<len(points):raise ValueError('invalid checkpoint')
                        s.position=tuple(points[index]);s.visited.add(s.position)
                    elif act in ('north','east','south','west') and act in s.legal_actions():s.step(act)
                    else:raise ValueError('invalid source intervention')
                    after=list(s.position);legal=s.legal_actions()
                    if len(legal)<2 or tuple(after) in all_goals:
                        raise ValueError('unsafe terminal or single-choice intervention')
                    for direction in legal:
                        t=s.clone();t.step(direction)
                        if t.position in all_goals:raise ValueError('intervention could make a candidate goal terminal')
                    new_resistance=min(2,resistance+1) if act==previous else max(0,resistance-1)
                    sample=maze_state_sample(s,uid=label)
                    sample.questions=[x for x in sample.questions if x.name=='action']
                    if len(sample.questions)!=1:raise ValueError('no unique Jevon choice')
                    sample.questions[0].probs=[0.0]*len(sample.questions[0].probs)
                    work.append((label,act,s,old,after,new_resistance,sample))
                with torch.inference_mode():answers=runner.answer([w[6] for w in work])
                by_id={x['uid']:x for x in answers};outputs={}
                for label,act,s,old,after,new_resistance,sample in work:
                    probs=by_id[label]['probabilities'];ranked=sorted(probs,key=lambda x:(-probs[x],x))
                    response=ranked[1 if new_resistance>=2 else 0]
                    if not s.step(response) or s.solved():raise ValueError('source did not execute a safe response')
                    outputs[label]={'intervention':act,'response':response,'before':old,'after_intervention':after,
                                    'after':list(s.position),'legal_actions':list(probs),
                                    'source_type':'real_jevon_matched_intervention'}
                    if label=='actual':
                        state=s;resistance=new_resistance;previous=act
                        trace.append({'turn':turn,'resistance':resistance,'model_top':ranked[0],
                                      'wrapper_choice':response,'model_probabilities':probs})
                    else:
                        alternative_trace.append({'turn':turn,'resistance':new_resistance,'model_top':ranked[0],
                                      'wrapper_choice':response,'model_probabilities':probs})
                send({'ok':True,'turn':turn,'lock_sha256':lock,'actual':outputs['actual'],'alternative':outputs['alternative']})
                turn+=1
            elif op=='reveal':
                if state is None or turn!=26:raise ValueError('reveal requires all 26 interactions')
                send({'ok':True,'private':private,'source_trace':trace,'alternative_source_trace':alternative_trace})
                public=private=state=None;turn=resistance=0;previous=None;trace=[];alternative_trace=[]
            elif op=='abandon':
                public=private=state=None;turn=resistance=0;previous=None;trace=[];alternative_trace=[];send({'ok':True})
            elif op=='quit':send({'ok':True});return
            else:raise ValueError('unknown operation')
        except Exception as exc:send({'ok':False,'error':type(exc).__name__+': '+str(exc)})

if __name__=='__main__':main()
