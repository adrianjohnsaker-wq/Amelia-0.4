"""Auditable opaque cyclic source based on the supplied stage-0.7 rules.

This file implements an engineered source in its own right; it can also mix a
preverified table of Jevon responses. This class itself does not call Jevon.
State, goals and the true switch are private to the source process.
"""
from __future__ import annotations
import copy
import random
from dataclasses import dataclass,field
from typing import Optional

ACTIONS=('ACT_ALPHA','ACT_BETA','ACT_GAMMA','PROBE_X','PROBE_Y','PROBE_Z')
EMISSIONS=('EMIT_K0','EMIT_K1','EMIT_K2','EMIT_K3','EMIT_K4')
GOALS=tuple('G%d'%i for i in range(8))
EMISSION_ZONES={'EMIT_K0':1,'EMIT_K1':3,'EMIT_K2':5,'EMIT_K3':7,'EMIT_K4':8}


@dataclass(frozen=True)
class CyclicGoalPolicy:
    goal_id:str
    target_residue:int
    syzygy_flip:bool
    stride:int


GOAL_POLICIES={p.goal_id:p for p in (
    CyclicGoalPolicy('G0',1,False,2),CyclicGoalPolicy('G1',8,True,4),
    CyclicGoalPolicy('G2',2,True,5),CyclicGoalPolicy('G3',7,False,7),
    CyclicGoalPolicy('G4',3,False,8),CyclicGoalPolicy('G5',6,True,2),
    CyclicGoalPolicy('G6',4,True,4),CyclicGoalPolicy('G7',5,False,5))}


def transition(goal:str,phase:int,tension:int,action:str):
    """Return (next phase, exact tension in hundredths, emission, momentum).

    The supplied rule is deterministic; integer hundredths avoid changing a
    threshold because of floating-point rounding. Momentum is the signed
    shortest direction of the observed phase change and is diagnostic only,
    matching the supplied code which did not use momentum in its transition.
    """
    if goal not in GOAL_POLICIES or action not in ACTIONS or not 0<=phase<9 or not 0<=tension<=100:
        raise ValueError('invalid source state or intervention')
    p=GOAL_POLICIES[goal]
    if action=='ACT_ALPHA':candidate=(phase+1)%9
    elif action=='ACT_BETA':candidate=(phase-2)%9
    elif action=='ACT_GAMMA':candidate=(phase*2)%9
    elif action=='PROBE_X':candidate=(phase+p.target_residue)%9
    elif action=='PROBE_Y':candidate=(9-phase)%9 if p.syzygy_flip else (phase+3)%9
    else:candidate=(phase*p.stride+1)%9
    if tension>65 and p.syzygy_flip:candidate=(9-candidate)%9
    diff=(p.target_residue-candidate)%9
    step=0 if diff==0 else (1 if diff<=4 else -1)
    new_phase=(candidate+step)%9
    new_tension=min(100,tension+30) if action.startswith('PROBE_') else max(0,tension-12)
    delta=(new_phase-phase)%9
    idx=(new_phase+delta)%5 if action.startswith('PROBE_') else (delta//2)%5
    momentum=0 if delta==0 else (1 if delta<=4 else -1)
    return new_phase,new_tension,EMISSIONS[idx],momentum


@dataclass
class OpaqueCyclicSource:
    seed:int
    active_goal:str='G0'
    phase:Optional[int]=None
    prev_phase:Optional[int]=None
    tension:int=20
    turn:int=0
    momentum:int=0
    history:list=field(default_factory=list)
    jevon_drive:Optional[list]=None
    emission_offset:int=0

    def __post_init__(self):
        self.rng=random.Random(self.seed)
        if self.phase is None:self.phase=self.rng.randrange(9)
        if self.prev_phase is None:self.prev_phase=self.phase
        if self.active_goal not in GOAL_POLICIES or not 0<=self.phase<9 or not 0<=self.prev_phase<9 or not 0<=self.tension<=100 or not 0<=self.emission_offset<5:
            raise ValueError('invalid initial source state')
        if self.jevon_drive is not None and (len(self.jevon_drive)!=8 or any(len(row)!=9 or any(x not in (0,1,2,3) for x in row) for row in self.jevon_drive)):
            raise ValueError('invalid Jevon goal-by-phase drive table')

    def set_goal(self,goal):
        if goal not in GOAL_POLICIES:raise ValueError('invalid goal')
        self.active_goal=goal

    def step(self,action):
        old=self.phase
        self.phase,self.tension,emission,self.momentum=transition(self.active_goal,old,self.tension,action)
        if self.jevon_drive is not None:
            drive=self.jevon_drive[GOALS.index(self.active_goal)][self.phase]
            emission=EMISSIONS[(EMISSIONS.index(emission)+drive)%5]
        emission=EMISSIONS[(EMISSIONS.index(emission)+self.emission_offset)%5]
        self.prev_phase=old;self.turn+=1
        self.history.append((self.turn,action,emission,self.active_goal))
        return emission

    def clone(self):
        return copy.deepcopy(self)

    def private_snapshot(self):
        return {'phase':self.phase,'prev_phase':self.prev_phase,'tension_hundredths':self.tension,
                'momentum':self.momentum,'active_goal':self.active_goal,'turn':self.turn,'emission_offset':self.emission_offset,
                'rng_state':repr(self.rng.getstate())}
