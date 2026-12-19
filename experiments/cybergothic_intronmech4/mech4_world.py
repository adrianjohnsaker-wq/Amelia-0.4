"""INTRON-MECH-4 harness: does lethality carry the residual protection on the R7 graft, in both topologies?  INTRON-MECH-3's machinery
(../cybergothic_intronmech3/mech3_world.py, imported unchanged, which imports INTRON-MECH-2's and the frozen CAN-2 engine) plus one factor, the one INTRON-RESID-5 applied to R6:
  NOKILL  a forecast of the graft's founder that expires unmet is removed and logged but does not kill its owner (the 0.4 energy stake is still paid at the forecast).
Arms: {natural graft, forced-active graft} x {D, DNK}; D = the three dangerous operations suppressed (INTRON-MECH-3's D), DNK = D with NOKILL.  The founder is followed for 48 units.
No random number is drawn by the factor.  Topology from CG_TOPOLOGY (hybrid | canonical)."""
import copy, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech3'))
import mech3_world as M3
from mech3_world import *  # noqa: F401,F403  (T, M7, BranchWorld, control_for, create_world, digest, ShadowJournal, DANGEROUS, SETS)
from mech3_world import T, BranchWorld, control_for, create_world, digest, ShadowJournal, SETS

ARMS4 = ('natural_D', 'active_D', 'natural_DNK', 'active_DNK')


class NoKillBranch(M3.WagerBranch):
    def __init__(self, *a, **k):
        self.nokill = False
        self.nonlethal_failures = 0
        super().__init__(*a, **k)

    def expire_forecast(self, ident):
        f = self.forecasts.get(ident)
        if self.nokill and f is not None and self._founder(f.agent):
            del self.forecasts[ident]
            self.nonlethal_failures += 1
            self.emit('prophecy_failure', prophecy=ident, agent=f.agent, zone=f.zone, target=f.target, lethal=False)
            return
        return super().expire_forecast(ident)


def run_seed(seed, arms=ARMS4):
    screen = create_world(seed, BranchWorld); screen.stop_when_graft = True; screen.advance(until_time=180.)
    if not screen.shadow.grafts:
        return {'seed': seed, 'eligible': False, 'topology': T.MODE}
    graft = copy.deepcopy(screen.shadow.grafts[0]); dispatch = graft['dispatch']
    event = copy.deepcopy(screen.log[graft['event_seq'] - 1]); t0 = dispatch[0]
    root = create_world(seed, NoKillBranch); root.pause_serial = dispatch[1]; root.advance(until_time=t0 + 1.)
    if not root.paused or list(root.queue[0]) != dispatch:
        raise AssertionError('could not pause before graft dispatch')
    if root.log != screen.log[:len(root.log)]:
        raise AssertionError('pre-graft replay diverged')
    pre = digest(root.snapshot())
    out = {}
    with tempfile.TemporaryDirectory() as d:
        journal = ShadowJournal(os.path.join(d, 'pre.sqlite')); journal.save(root)
        for arm in arms:
            base, key = arm.split('_')
            w = journal.load(world_cls=NoKillBranch)
            assert digest(w.snapshot()) == pre
            w.suppressed_set = SETS['D']; w.nokill = (key == 'DNK')
            w.control = control_for(graft, event, 'natural' if base == 'natural' else 'recipient_active')
            w.advance(until_time=t0 + 48.)
            if not w.control['fired']:
                raise AssertionError('selected intervention did not run')
            founder = graft['founder']
            later = w.log[graft['event_seq']:]
            death = next((e for e in later if e['event'] == 'death' and e['agent'] == founder), None)
            ids = {e['prophecy'] for e in later if e['event'] == 'prophecy' and e.get('agent') == founder}
            out[arm] = {'survived': int(founder in w.agents), 'death_cause': death['cause'] if death else None,
                        'meltdown': int(bool(death and death['cause'] == 'meltdown')),
                        'executed': dict(sorted(w.executed.items())), 'suppressed': dict(sorted(w.suppressed.items())),
                        'forecasts': len(ids), 'forecast_failures': sum(1 for e in later if e['event'] == 'prophecy_failure' and e['prophecy'] in ids),
                        'nonlethal_failures': w.nonlethal_failures, 'event_sha256': digest(w.log)}
        journal.close()
    return {'seed': seed, 'eligible': True, 'topology': T.MODE, 'time': t0, 'founder': graft['founder'], 'arms': out}
