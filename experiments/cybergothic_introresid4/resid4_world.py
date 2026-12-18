"""INTRON-RESID-4 harness: count-matched exposure.  INTRON-RESID-1's world (imported unchanged) with a cap on the number of Chrono operations the recipient
may execute.  In each population the intact-stop arm runs with only the five Chrono operations running (RESID-2's CONLY set; everything else, the dangerous three
included, suppressed).  Its number n of executed Chrono operations over the 24-unit follow-up is recorded.  The ruptured-stop arm is then run twice: uncapped
(CONLY) and capped (CAP): the first n Chrono operations it reaches run and every later one is suppressed.  The cap is applied in the same way to a ruptured
recipient that dies early.  No random draw.  Arms: intact_CONLY, ruptured_CONLY, ruptured_CAP, and an intact_ALL / ruptured_ALL ceiling anchor pair."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_introresid'))
import resid_world as R
import stop_trial as T
from pilot_stop_screen import create_world
from reactor import digest

ALL_OPS, CHRONO = R.ALL_OPS, R.CHRONO
R.SETS.setdefault('CONLY', ALL_OPS - CHRONO)
assert R.SETS['CONLY'] == ALL_OPS - CHRONO
ARMS4 = ('intact_CONLY', 'ruptured_CONLY', 'ruptured_CAP', 'intact_ALL', 'ruptured_ALL')


class CapWorld(R.ResidWorld):
    def __init__(self, *args, **kwargs):
        self.chrono_cap = None      # None: no cap
        self.chrono_seen = 0
        super().__init__(*args, **kwargs)

    def execute(self, agent, op, operand):
        p = self.intervention
        if (self.chrono_cap is not None and op in CHRONO and p is not None and self.intervention_applied and agent.ident == p['target']
                and self._silent_id != agent.ident and op not in self.suppressed_set):
            if self.chrono_seen >= self.chrono_cap:
                self.suppressed[op] = self.suppressed.get(op, 0) + 1
                self.emit('op_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.chrono_seen += 1
        return super().execute(agent, op, operand)


def run_seed(seed, cap_override=None):
    screen = create_world(seed); screen.advance(until_time=180.)
    selection = T.select_event(screen.log)
    if selection is None:
        return {'seed': seed, 'eligible': False}
    replay = create_world(seed, CapWorld)
    replay.pause_action = selection['action']
    try:
        replay.advance(until_time=180.)
    except T.PauseAction as ex:
        pending = ex.ident
    else:
        raise AssertionError('screened action was not found in replay')
    assert pending == selection['attacker']
    t0 = replay.now; initial = digest(replay.snapshot())
    out = {}; n = None
    for arm in ARMS4:
        stop, key = arm.split('_')
        w = copy.deepcopy(replay)
        assert digest(w.snapshot()) == initial
        w.suppressed_set = R.SETS['CONLY'] if key == 'CAP' else R.SETS[key]
        if key == 'CAP':
            w.chrono_cap = n if cap_override is None else cap_override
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
        if arm == 'intact_CONLY':
            n = sum(w.executed.get(o, 0) for o in CHRONO)
            out[arm]['chrono_executed'] = n
        if key == 'CAP':
            out[arm]['cap'] = w.chrono_cap
    return {'seed': seed, 'eligible': True, 'time': t0, 'target': pending, 'arms': out}
