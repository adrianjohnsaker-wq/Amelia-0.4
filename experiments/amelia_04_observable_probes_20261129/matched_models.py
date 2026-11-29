"""Matched interaction models for the engineered-pulse Amelia research port.

All readers receive identical public source histories. The adaptive baseline
knows the disclosed wrapper rule but not the Jevon checkpoint or hidden goals.
"""
import math
import sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'amelia_05_nonstationary_20261129'
PREVIOUS=HERE.parent/'jevon_interface_20261129'
sys.path[:0]=[str(OLD),str(PREVIOUS)]
from readers import (MazeModel, ChangePointReader, num_vector, goal_features,
                     model_goals, NAMES)
sys.path.insert(0,str(HERE))
from adaptive_mesh import EncounterProcess, SurpriseGain, receive
from probe_policy import pick_action
from exact_observer import next_resistance
from probe_design import expected_information

DIRECTIONS=('north','east','south','west')
ACTIONS=DIRECTIONS+tuple('pulse%d'%i for i in range(12))
LEARNED=('dynamic','fixed','no_mesh','linguistic')
MATCHED=LEARNED+('history_maze',)
START_ZONES=(1,2,4,5,7,8)


def response_likelihood(model, after, goal, beta, noise, resistance):
    """Geometric surrogate that models the disclosed first/second-rank rule."""
    base=model.action_probabilities(tuple(after),goal,beta)
    actions=list(base)
    if resistance>=2:
        second={a:0.0 for a in actions}
        for first in actions:
            remaining=sum(base[a] for a in actions if a!=first)
            if remaining>0:
                for a in actions:
                    if a!=first:second[a]+=base[first]*base[a]/remaining
        total=sum(second.values())
        base={a:second[a]/total for a in actions}
    out={a:0.0 for a in DIRECTIONS}
    for a in actions:out[a]=(1-noise)*base[a]+noise/len(actions)
    return out


def after_intervention(model, public, position, action):
    if action.startswith('pulse'):
        idx=int(action[5:])
        return tuple(public['probe_layout']['checkpoints'][idx])
    return model.move(tuple(position),action)


def eligible_actions(model,public,position):
    goals=set(model.candidates.values())
    eligible=['pulse%d'%i for i in range(len(public['probe_layout']['checkpoints']))]
    for action in model.legal_actions(tuple(position)):
        after=model.move(tuple(position),action)
        legal=model.legal_actions(after)
        if len(legal)<2 or after in goals or any(model.move(after,r) in goals for r in legal):continue
        eligible.append(action)
    return sorted(eligible)


def response_distribution(model,public,position,action,p,beta,noise,resistance,previous):
    after=after_intervention(model,public,position,action)
    state=next_resistance(resistance,previous,action)
    result={a:0.0 for a in DIRECTIONS}
    for i,g in enumerate(NAMES):
        source=response_likelihood(model,after,g,beta,noise,state)
        for a in DIRECTIONS:result[a]+=float(p[i])*source[a]
    return result


def action_information(model,public,position,action,p,beta,noise,resistance,previous):
    after=after_intervention(model,public,position,action)
    state=next_resistance(resistance,previous,action)
    probs=[response_likelihood(model,after,g,beta,noise,state) for g in NAMES]
    # Mutual information in nats with the same calibrated surrogate for all arms.
    entropy=lambda v:-sum(float(x)*math.log(float(x)) for x in v if x>0)
    prior_entropy=entropy(p);expected=0.0
    for a in DIRECTIONS:
        weights=np.asarray([float(p[i])*probs[i][a] for i in range(8)])
        mass=float(weights.sum())
        if mass:expected+=mass*entropy(weights/mass)
    return prior_entropy-expected


def linguistic_vector(history,surprises):
    last=[]
    for item in history[-4:]:
        action=item['intervention']
        last += [float(action==a) for a in DIRECTIONS]
        pulse=action.startswith('pulse')
        index=int(action[5:]) if pulse else 0
        last += [float(bool(index & (1<<bit))) if pulse else 0.0 for bit in range(4)]
        last += [float(pulse)]
        last += [float(item['response']==a) for a in DIRECTIONS]
    last=[0.0]*(52-len(last))+last
    n=max(1,len(history))
    counts=[sum(item['response']==a for item in history)/n for a in DIRECTIONS]
    tail=([0.0]*3+list(surprises))[-3:]
    v=last+counts+[len(history)/26.0]+tail
    if len(v)!=60:raise ValueError('linguistic representation must be matched at 60 values')
    return v


def new_context(initial_zone,kind):
    if kind not in MATCHED:raise ValueError('unknown reader')
    process=EncounterProcess(current_zone=initial_zone) if kind in ('dynamic','fixed','no_mesh') else None
    return {'kind':kind,'process':process,'gain':SurpriseGain() if kind=='dynamic' else None,
            'history':[],'surprise':[],'traces':[]}


def representation(ctx):
    if ctx['process'] is not None:
        return num_vector(ctx['process'],ctx['traces'],ctx['surprise'],ctx['kind']!='no_mesh')
    if ctx['kind']=='linguistic':return linguistic_vector(ctx['history'],ctx['surprise'])
    raise ValueError('history baseline is not fitted')


def goal_belief(ctx,model,position,prior,fitted):
    if ctx['kind']=='history_maze' or fitted is None:return np.asarray(prior,dtype=float)
    return model_goals(model,tuple(position),prior,representation(ctx),fitted['arms'][ctx['kind']])


def choose(ctx,model,public,position,p,beta,noise,resistance,previous):
    actions=eligible_actions(model,public,position)
    information={a:action_information(model,public,position,a,p,beta,noise,resistance,previous) for a in actions}
    probes={a for a in actions if a.startswith('pulse')}
    tension=float(ctx['process'].governor.telemetry()['deformationFieldTension']) if ctx['process'] is not None else 0.0
    mode='amelia' if ctx['process'] is not None else ('linguistic' if ctx['kind']=='linguistic' else 'history')
    action,details=pick_action(information,probes,list(map(float,p)),tension,mode)
    return action,{'expected_information':information,**details}


def update_context(ctx,action,response,forecast,observation,case_id,turn):
    probability=float(forecast[response])
    if ctx['process'] is not None:
        trace=receive(ctx['process'],action,response,forecast,case_id,turn,ctx['kind'],ctx['gain'])
        ctx['traces'].append(trace)
    else:trace=None
    ctx['surprise'].append(min(1.0,-math.log(max(probability,1e-12))/math.log(4)))
    ctx['history'].append(observation)
    return trace


def update_filter(filter_,model,after,response,beta,noise,resistance,turn):
    q=[response_likelihood(model,after,g,beta,noise,resistance)[response] for g in NAMES]
    filter_.update(turn,q)
