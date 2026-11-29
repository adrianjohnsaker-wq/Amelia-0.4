"""Exact Bayesian filtering for the disclosed, deterministic cyclic source.

The change time, goals and initial phase are latent. The model family is known
only to the ideal observer; no true private state is supplied to predict/update.
"""
import numpy as np
from opaque_source import ACTIONS,EMISSIONS,GOALS,GOAL_POLICIES

TARGET=np.asarray([GOAL_POLICIES[g].target_residue for g in GOALS],dtype=np.int16)
FLIP=np.asarray([GOAL_POLICIES[g].syzygy_flip for g in GOALS],dtype=bool)
STRIDE=np.asarray([GOAL_POLICIES[g].stride for g in GOALS],dtype=np.int16)


def vector_transition(goals,phase,tension,action,jevon_drive=None,emission_offset=None):
    if action not in ACTIONS or not 0<=tension<=100:raise ValueError('invalid action or tension')
    targets=TARGET[goals];flips=FLIP[goals];strides=STRIDE[goals]
    if action=='ACT_ALPHA':p=(phase+1)%9
    elif action=='ACT_BETA':p=(phase-2)%9
    elif action=='ACT_GAMMA':p=(phase*2)%9
    elif action=='PROBE_X':p=(phase+targets)%9
    elif action=='PROBE_Y':p=np.where(flips,(9-phase)%9,(phase+3)%9)
    else:p=(phase*strides+1)%9
    if tension>65:p=np.where(flips,(9-p)%9,p)
    diff=(targets-p)%9
    nxt=(p+np.where(diff==0,0,np.where(diff<=4,1,-1)))%9
    delta=(nxt-phase)%9
    idx=(nxt+delta)%5 if action.startswith('PROBE_') else (delta//2)%5
    if jevon_drive is not None:
        drive=np.asarray(jevon_drive,dtype=np.int16)
        if drive.shape!=(8,9):raise ValueError('invalid Jevon drive table')
        idx=(idx+drive[goals,nxt])%5
    if emission_offset is not None:idx=(idx+emission_offset)%5
    new_tension=min(100,tension+30) if action.startswith('PROBE_') else max(0,tension-12)
    return nxt,idx,new_tension


class ExactCyclicObserver:
    def __init__(self,switch_range=range(7,12),jevon_drive=None,emission_offsets=(0,)):
        hypotheses=[(old,new,r,p,offset) for old in range(8) for new in range(8) if old!=new
                    for r in switch_range for p in range(9) for offset in emission_offsets]
        h=np.asarray(hypotheses,dtype=np.int16)
        if not len(h):raise ValueError('empty switch prior')
        self.old,self.new,self.rupture,self.phase,self.offset=h.T.copy()
        self.weights=np.full(len(h),1.0/len(h),dtype=np.float64)
        self.turn=0;self.tension=20
        self.jevon_drive=None if jevon_drive is None else np.asarray(jevon_drive,dtype=np.int16)

    def current_goals(self):return np.where(self.turn>=self.rupture,self.new,self.old)

    def goal_probabilities(self):
        out=np.bincount(self.current_goals(),weights=self.weights,minlength=8)
        return {g:float(out[i]) for i,g in enumerate(GOALS)}

    def forecast(self,action):
        _,out,_=vector_transition(self.current_goals(),self.phase,self.tension,action,self.jevon_drive,self.offset)
        p=np.bincount(out,weights=self.weights,minlength=5)
        return {e:float(p[i]) for i,e in enumerate(EMISSIONS)}

    def observe(self,action,emission):
        if emission not in EMISSIONS:raise ValueError('unknown source emission')
        next_phase,out,tension=vector_transition(self.current_goals(),self.phase,self.tension,action,self.jevon_drive,self.offset)
        self.weights*=out==EMISSIONS.index(emission)
        mass=float(self.weights.sum())
        if mass<=0:raise ValueError('observation impossible under exact source model')
        self.weights/=mass;self.phase=next_phase;self.tension=tension;self.turn+=1

    def clone(self):
        import copy
        return copy.deepcopy(self)
