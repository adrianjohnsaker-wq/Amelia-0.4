"""INTRON-MECH-1 harness: the frozen R6 / BIRTH-1 trial world (engine/stop_trial.py, unchanged) plus one factor,
suppression of the recipient's dangerous opcodes (overclock, shrapnel, catastrophe) after the contact.

The suppression is the one R4-REP used: when the target is about to execute one of the three heat-raising Amphi operations
(and the interpreter is not already treating the action as a silent no-op), the operation is skipped.  The action's foraging,
metabolism, heat decay and every other rule are untouched.  It draws no random numbers.  With suppress=False the
trial is exactly stop_trial.run_seed's (regress_mech.py checks this against the public BIRTH-1 reduced data)."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'engine'))
import stop_trial as T
from pilot_stop_screen import create_world
from reactor import digest

DANGEROUS = frozenset(('overclock', 'shrapnel', 'catastrophe'))
STOPS = ('intact', 'ruptured', 'active')
ARMS = tuple(f'{s}_{d}' for s in STOPS for d in ('execute', 'suppress'))


class MechWorld(T.TrialWorld):
    def __init__(self, *args, **kwargs):
        self.suppress = False
        self.dangerous_executed = 0
        self.dangerous_suppressed = 0
        super().__init__(*args, **kwargs)

    def execute(self, agent, op, operand):
        p = self.intervention
        if (p is not None and self.intervention_applied and agent.ident == p['target']
                and self._silent_id != agent.ident and op in DANGEROUS):
            if self.suppress:
                self.dangerous_suppressed += 1
                self.emit('danger_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.dangerous_executed += 1
        return super().execute(agent, op, operand)


def follow_extra(world, p, mark):
    """Extra read-only outcomes from the event log after the contact marker."""
    target = p['target']
    later = world.log[mark:]
    melt = any(e['event'] == 'meltdown' and e['agent'] == target for e in later)
    return {'meltdown': int(melt), 'dangerous_executed': world.dangerous_executed,
            'dangerous_suppressed': world.dangerous_suppressed}


def run_seed(seed, arms=ARMS):
    screen = create_world(seed); screen.advance(until_time=180.)
    selection = T.select_event(screen.log)
    if selection is None:
        return {'seed': seed, 'eligible': False}
    replay = create_world(seed, MechWorld)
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
        stop, mode = arm.split('_')
        w = copy.deepcopy(replay)
        assert digest(w.snapshot()) == initial
        w.suppress = (mode == 'suppress')
        w.intervention = {**selection, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        if not w.intervention_applied:
            raise AssertionError('chosen natural infection was not encountered')
        marks = [i for i, e in enumerate(w.log) if e['event'] == 'trial_contact']
        assert len(marks) == 1
        mark = marks[0] + 1
        w.advance(until_time=t0 + 24.)
        long = T.follow(w, selection, mark, 24.)
        out[arm] = {'survived': long['survived'], 'births': long['descendant_births'],
                    'target_actions': long['target_actions'], **follow_extra(w, selection, mark),
                    'event_sha256': digest(w.log)}
    return {'seed': seed, 'eligible': True, 'time': t0, 'target': pending, 'arms': out}
