"""INTRON-CLOSE-1 harness: does the mechanism chain close in a free-running host?  INTRON-RESID-7's WagerWorld (imported unchanged; it imports INTRON-RESID-6's
world, the frozen CAN-2 engine with topology from CG_TOPOLOGY = hybrid | canonical, and the older engine's stop_trial) with a different set of arms.  Here the
recipient is NOT restricted to a family: every operation runs unless the arm names it.
Arms (stop in {intact, ruptured}), over the same natural encounter and the same 24-unit follow-up as INTRON-RESID-1, 6 and 7:
  N     nothing suppressed (the free-running host)
  NK    N, and a failed forecast of the recipient is non-fatal (0.4 stake still paid)
  D     overclock, shrapnel and catastrophe suppressed (the three dangerous operations); everything else runs
  DNK   D and non-fatal failure                                   (the chain: no dangerous operation, no lethal failure)
  CAPN  ruptured only: N, with the recipient's prophecy executions capped at n_N, the number the intact recipient executed in its N arm
  CAPD  ruptured only: D, with the cap n_D from the intact recipient's D arm
Interventions act on the recipient only, after the contact, and draw no random number."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_introresid7'))
import resid7_world as W
import stop_trial as T
from pilot_stop_screen import create_world
from reactor import digest

TOPO = W.TOPO
SETS = {'N': frozenset(), 'NK': frozenset(), 'D': W.R.DANGEROUS, 'DNK': W.R.DANGEROUS, 'CAPN': frozenset(), 'CAPD': W.R.DANGEROUS}
ARMS = ('intact_N', 'ruptured_N', 'intact_NK', 'ruptured_NK', 'intact_D', 'ruptured_D', 'intact_DNK', 'ruptured_DNK', 'ruptured_CAPN', 'ruptured_CAPD')


def run_seed(seed, arms=ARMS, cap_override=None):
    screen = create_world(seed); screen.advance(until_time=180.)
    selection = T.select_event(screen.log)
    if selection is None:
        return {'seed': seed, 'eligible': False, 'topology': TOPO.MODE}
    replay = create_world(seed, W.WagerWorld)
    replay.pause_action = selection['action']
    try:
        replay.advance(until_time=180.)
    except T.PauseAction as ex:
        pending = ex.ident
    else:
        raise AssertionError('screened action was not found in replay')
    assert pending == selection['attacker']
    t0 = replay.now; initial = digest(replay.snapshot())
    out = {}; n = {'N': None, 'D': None}
    for arm in arms:
        stop, key = arm.split('_')
        w = copy.deepcopy(replay)
        assert digest(w.snapshot()) == initial
        w.suppressed_set = SETS[key]
        if key in ('NK', 'DNK'): w.nokill = True
        if key in ('CAPN', 'CAPD'):
            w.prophecy_cap = (n['N'] if key == 'CAPN' else n['D']) if cap_override is None else cap_override
        w.intervention = {**selection, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        if not w.intervention_applied:
            raise AssertionError('chosen natural infection was not encountered')
        marks = [i for i, e in enumerate(w.log) if e['event'] == 'trial_contact']
        assert len(marks) == 1
        mark = marks[0] + 1
        w.advance(until_time=t0 + 24.)
        long = T.follow(w, selection, mark, 24.)
        tgt = selection['target']; ev = w.log[mark:]
        melt = any(e['event'] == 'meltdown' and e['agent'] == tgt for e in ev)
        ids = {e['prophecy'] for e in ev if e['event'] == 'prophecy' and e.get('agent') == tgt}
        out[arm] = {'survived': long['survived'], 'births': long['descendant_births'], 'target_actions': long['target_actions'], 'meltdown': int(melt),
                    'executed': dict(sorted(w.executed.items())), 'suppressed': dict(sorted(w.suppressed.items())),
                    'stop_digits': w.log[marks[0]]['edited'][selection['span']['stop']:selection['span']['stop'] + 2],
                    'forecasts': len(ids), 'forecast_failures': sum(1 for e in ev if e['event'] == 'prophecy_failure' and e['prophecy'] in ids),
                    'failed_prophecy_deaths': sum(1 for e in ev if e['event'] == 'death' and e.get('agent') == tgt and e['cause'] == 'failed_prophecy'),
                    'event_sha256': digest(w.log)}
        if arm == 'intact_N': n['N'] = w.executed.get('prophecy', 0); out[arm]['prophecy_executed'] = n['N']
        if arm == 'intact_D': n['D'] = w.executed.get('prophecy', 0); out[arm]['prophecy_executed'] = n['D']
        if key in ('CAPN', 'CAPD'): out[arm]['cap'] = w.prophecy_cap
    return {'seed': seed, 'eligible': True, 'topology': TOPO.MODE, 'time': t0, 'target': pending, 'arms': out}
