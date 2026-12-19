"""INTRON-RESID-6 harness: the R6 stop-codon trial (INTRON-MECH-1's / INTRON-RESID-1's design) on the engine that carries the topology switch.
Engine modules come from ../cybergothic_intronmech_r7/engine (CAN-2's frozen engine, topology from CG_TOPOLOGY = hybrid | canonical); the trial module stop_trial.py
(selection of a natural infection into a vulnerable intron, stop rupture, 24-unit follow-up) is imported unchanged from ../cybergothic_intronmech/engine, where it
resolves its own imports to the engine modules above.  The suppression factor is INTRON-RESID-1's (ResidWorld re-stated here only so that mech_world, which puts
the older engine first on the path, is not imported).
Sets: N none; D the dangerous three; DC D plus the five Chrono operations; PROPH every operation except prophecy.  Arms: {intact, ruptured} x sets."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R7 = os.path.join(HERE, '..', 'cybergothic_intronmech_r7', 'engine')
sys.path.insert(0, R7); sys.path.append(os.path.join(HERE, '..', 'cybergothic_intronmech', 'engine'))
import topology as TOPO
import stop_trial as T
from pilot_stop_screen import create_world
from reactor import digest

assert T.__file__.endswith(os.path.join('cybergothic_intronmech', 'engine', 'stop_trial.py'))
import digit_world as _dw
assert os.path.abspath(_dw.__file__).startswith(os.path.abspath(R7)), _dw.__file__

DANGEROUS = frozenset(('overclock', 'shrapnel', 'catastrophe'))
CHRONO = frozenset(('freeze', 'replay', 'prophecy', 'delay', 'recall'))
ALL_OPS = frozenset(('freeze', 'replay', 'prophecy', 'delay', 'recall', 'infect', 'fission', 'scavenge', 'timesplice', 'decoy',
                     'overclock', 'invert', 'shrapnel', 'catastrophe', 'corrupt'))
SETS = {'N': frozenset(), 'D': DANGEROUS, 'DC': DANGEROUS | CHRONO, 'PROPH': ALL_OPS - {'prophecy'}}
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
        return {'seed': seed, 'eligible': False, 'topology': TOPO.MODE}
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
        later = w.log[mark:]
        ids = {e['prophecy'] for e in later if e['event'] == 'prophecy' and e.get('agent') == selection['target']}
        out[arm] = {'survived': long['survived'], 'births': long['descendant_births'], 'target_actions': long['target_actions'],
                    'meltdown': int(melt), 'executed': dict(sorted(w.executed.items())), 'suppressed': dict(sorted(w.suppressed.items())),
                    'forecasts': len(ids), 'forecast_failures': sum(1 for e in later if e['event'] == 'prophecy_failure' and e['prophecy'] in ids),
                    'event_sha256': digest(w.log)}
    return {'seed': seed, 'eligible': True, 'topology': TOPO.MODE, 'time': t0, 'target': pending, 'arms': out}
