"""INTRON-RESID-1 harness: INTRON-MECH-1's trial (frozen, imported from ../cybergothic_intronmech) with a graded suppression factor.

After the contact, whenever the *recipient* is about to execute an operation in the suppressed set (and the interpreter is not already treating
the action as a silent no-op), the operation is skipped.  Sets (cumulative):
  N    none (R6's trial exactly)
  D    the three dangerous opcodes: overclock, shrapnel, catastrophe   (INTRON-MECH-1's suppression)
  DF   D plus fission
  DZ   D plus the five Zino operations (infect, fission, scavenge, timesplice, decoy)
  DC   D plus the five Chrono operations (freeze, replay, prophecy, delay, recall)
  DA   D plus the other two Amphi operations (invert, corrupt)
  ALL  every operation: the recipient's non-neutral opcodes are all skipped for the follow-up
The action's foraging, metabolism, heat decay and every other rule are untouched; no random number is drawn."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.join(HERE, '..', 'cybergothic_intronmech')
sys.path.insert(0, os.path.join(MECH, 'engine')); sys.path.insert(0, MECH)
import stop_trial as T
from pilot_stop_screen import create_world
from reactor import digest
import mech_world as M

DANGEROUS = M.DANGEROUS
ALL_OPS = frozenset(('freeze', 'replay', 'prophecy', 'delay', 'recall', 'infect', 'fission', 'scavenge', 'timesplice', 'decoy',
                     'overclock', 'invert', 'shrapnel', 'catastrophe', 'corrupt'))
ZINO = frozenset(('infect', 'fission', 'scavenge', 'timesplice', 'decoy'))
CHRONO = frozenset(('freeze', 'replay', 'prophecy', 'delay', 'recall'))
AMPY2 = frozenset(('invert', 'corrupt'))
SETS = {'N': frozenset(), 'D': DANGEROUS, 'DF': DANGEROUS | {'fission'}, 'DZ': DANGEROUS | ZINO, 'DC': DANGEROUS | CHRONO,
        'DA': DANGEROUS | AMPY2, 'ALL': ALL_OPS}
STOPS = ('intact', 'ruptured')
ARMS = tuple(f'{s}_{k}' for s in STOPS for k in SETS)


class ResidWorld(T.TrialWorld):
    def __init__(self, *args, **kwargs):
        self.suppressed_set = frozenset()
        self.executed = {}
        self.suppressed = {}
        super().__init__(*args, **kwargs)

    def execute(self, agent, op, operand):
        p = self.intervention
        if p is not None and self.intervention_applied and agent.ident == p['target'] and self._silent_id != agent.ident:
            if op in self.suppressed_set:
                self.suppressed[op] = self.suppressed.get(op, 0) + 1
                self.emit('danger_suppressed' if op in DANGEROUS else 'op_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.executed[op] = self.executed.get(op, 0) + 1
        return super().execute(agent, op, operand)


def run_seed(seed, arms=ARMS):
    screen = create_world(seed); screen.advance(until_time=180.)
    selection = T.select_event(screen.log)
    if selection is None:
        return {'seed': seed, 'eligible': False}
    replay = create_world(seed, ResidWorld)
    replay.pause_action = selection['action']
    try:
        replay.advance(until_time=180.)
    except T.PauseAction as ex:
        pending = ex.ident
    else:
        raise AssertionError('screened action was not found in replay')
    assert pending == selection['attacker']
    t0 = replay.now; initial = digest(replay.snapshot())
    out = {}
    for arm in arms:
        stop, key = arm.split('_')
        w = copy.deepcopy(replay)
        assert digest(w.snapshot()) == initial
        w.suppressed_set = SETS[key]
        w.intervention = {**selection, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        if not w.intervention_applied:
            raise AssertionError('chosen natural infection was not encountered')
        marks = [i for i, e in enumerate(w.log) if e['event'] == 'trial_contact']
        assert len(marks) == 1
        mark = marks[0] + 1
        w.advance(until_time=t0 + 24.)
        long = T.follow(w, selection, mark, 24.)
        melt = any(e['event'] == 'meltdown' and e['agent'] == selection['target'] for e in w.log[mark:])
        out[arm] = {'survived': long['survived'], 'births': long['descendant_births'], 'target_actions': long['target_actions'],
                    'meltdown': int(melt), 'executed': dict(sorted(w.executed.items())), 'suppressed': dict(sorted(w.suppressed.items())),
                    'event_sha256': digest(w.log)}
    return {'seed': seed, 'eligible': True, 'time': t0, 'target': pending, 'arms': out}
