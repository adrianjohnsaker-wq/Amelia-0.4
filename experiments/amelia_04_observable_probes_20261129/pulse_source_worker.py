"""Independent real-Jevon source for engineered checkpoint-pulse preflight.

An intervention deliberately relocates the source to a public checkpoint.
The source's hidden goal and switch remain inside this process until turn 26.
This laboratory adapter is not the live tablet or an unidentified entity.
"""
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


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)


def digest(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def send(x):
    print(canonical(x),flush=True)


def main():
    runner=load_runner(JEVON/'third_party/jevon/runs/jevon-final')
    public=private=state=None
    turn=resistance=0
    previous=None
    trace=[]
    send({'ok':True,'ready':True})
    for line in sys.stdin:
        try:
            q=json.loads(line);op=q['op']
            if op=='init':
                if state is not None:
                    raise ValueError('finish or abandon the previous case')
                seed=int(q['maze_seed']);case_id=q['case_id'];limit=int(q['max_probes'])
                public=observable_board(seed,limit)
                before=secrets.randbelow(8)
                options=[i for i in range(8) if i!=before]
                private={'case_id':case_id,'goal_before':before,'goal_after':options[secrets.randbelow(7)],
                         'rupture_turn':7+secrets.randbelow(5),'salt':secrets.token_hex(32)}
                walls=frozenset((r,c) for r,row in enumerate(public['rows']) for c,x in enumerate(row) if x=='#')
                state=MazeState(len(public['rows']),walls,tuple(public['start']),tuple(public['candidates']['G%d'%before]),
                                'tree',seed,visited={tuple(public['start'])})
                runner.reset_cache();turn=resistance=0;previous=None;trace=[]
                send({'ok':True,'case_id':case_id,'commitment':digest(private),**public})
            elif op=='step':
                lock=q.get('lock_sha256')
                if state is None or q['turn']!=turn or not isinstance(lock,str) or len(lock)!=64 or any(x not in '0123456789abcdef' for x in lock):
                    raise ValueError('invalid case, turn, or prediction lock')
                action=q['action']
                if not action.startswith('pulse') or not action[5:].isdigit():
                    raise ValueError('preflight accepts only checkpoint pulses')
                index=int(action[5:]);points=public['probe_layout']['checkpoints']
                if not 0<=index<len(points):
                    raise ValueError('invalid checkpoint')
                goal_idx=private['goal_before'] if turn<private['rupture_turn'] else private['goal_after']
                state.goal=tuple(public['candidates']['G%d'%goal_idx])
                before=list(state.position)
                state.position=tuple(points[index]);state.visited.add(state.position)
                after_intervention=list(state.position)
                if state.solved() or len(state.legal_actions())<2:
                    raise ValueError('checkpoint is terminal or has no Jevon choice')
                resistance=min(2,resistance+1) if action==previous else max(0,resistance-1)
                previous=action
                sample=maze_state_sample(state,uid='source')
                sample.questions=[item for item in sample.questions if item.name=='action']
                if len(sample.questions)!=1:
                    raise ValueError('no unique Jevon action question')
                sample.questions[0].probs=[0.0]*len(sample.questions[0].probs)
                with torch.inference_mode(): answers=runner.answer([sample])
                if len(answers)!=1:
                    raise ValueError('source gave no unique answer')
                probs=answers[0]['probabilities']
                ranking=sorted(probs,key=lambda x:(-probs[x],x))
                response=ranking[1 if resistance>=2 else 0]
                if not state.step(response) or state.solved():
                    raise ValueError('source response failed or reached a candidate goal')
                trace.append({'turn':turn,'resistance':resistance,'model_top':ranking[0],
                              'wrapper_choice':response,'model_probabilities':probs})
                send({'ok':True,'turn':turn,'lock_sha256':lock,'intervention':action,'before':before,
                      'after_intervention':after_intervention,'response':response,'after':list(state.position),
                      'legal_actions':list(probs),'source_type':'real_jevon_checkpoint_pulse'})
                turn+=1
            elif op=='reveal':
                if state is None or turn!=26:
                    raise ValueError('reveal requires all 26 source responses')
                send({'ok':True,'private':private,'source_trace':trace})
                public=private=state=None;turn=resistance=0;previous=None;trace=[]
            elif op=='abandon':
                public=private=state=None;turn=resistance=0;previous=None;trace=[]
                send({'ok':True})
            elif op=='quit':
                send({'ok':True});return
            else:raise ValueError('unknown operation')
        except Exception as exc:
            send({'ok':False,'error':type(exc).__name__+': '+str(exc)})

if __name__=='__main__':main()
