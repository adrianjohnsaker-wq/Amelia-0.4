"""INTRON-MECH-5 harness: is it the count?  The R7 graft's counterpart of INTRON-RESID-5's prophecy cap.  INTRON-MECH-3's machinery (../cybergothic_intronmech3/mech3_world.py,
imported unchanged, with the frozen CAN-2 engine) plus one factor:
  PCAP  the founder of a forced-active graft may execute only n prophecy operations after the graft (n = the number the natural graft's founder executed in the same population,
        both with the dangerous three suppressed); every later prophecy operation is skipped before its random draw, exactly as a suppressed operation is.  The other four
        Chrono operations are not capped.  When n is 0 the founder executes no prophecy operation.
Arms per population: natural_D, active_D (INTRON-MECH-3's D arms) and active_PCAP.  The founder is followed for 48 units.  Topology from CG_TOPOLOGY (hybrid | canonical)."""
import copy, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_intronmech3'))
import mech3_world as M3
from mech3_world import T, BranchWorld, control_for, create_world, digest, ShadowJournal, SETS

ARMS5 = ('natural_D', 'active_D', 'active_PCAP')


class CapBranch(M3.WagerBranch):
    def __init__(self, *a, **k):
        self.prophecy_cap = None
        self.prophecy_seen = 0
        super().__init__(*a, **k)

    def execute(self, agent, op, operand):
        if (self.prophecy_cap is not None and op == 'prophecy' and self._founder(agent.ident) and self._silent_id != agent.ident
                and op not in self.suppressed_set):
            if self.prophecy_seen >= self.prophecy_cap:
                self.suppressed[op] = self.suppressed.get(op, 0) + 1
                self.emit('op_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.prophecy_seen += 1
        return super().execute(agent, op, operand)


def run_seed(seed, arms=ARMS5, cap_override=None):
    screen = create_world(seed, BranchWorld); screen.stop_when_graft = True; screen.advance(until_time=180.)
    if not screen.shadow.grafts:
        return {'seed': seed, 'eligible': False, 'topology': T.MODE}
    graft = copy.deepcopy(screen.shadow.grafts[0]); dispatch = graft['dispatch']
    event = copy.deepcopy(screen.log[graft['event_seq'] - 1]); t0 = dispatch[0]
    root = create_world(seed, CapBranch); root.pause_serial = dispatch[1]; root.advance(until_time=t0 + 1.)
    if not root.paused or list(root.queue[0]) != dispatch:
        raise AssertionError('could not pause before graft dispatch')
    if root.log != screen.log[:len(root.log)]:
        raise AssertionError('pre-graft replay diverged')
    pre = digest(root.snapshot())
    out = {}; n = None
    with tempfile.TemporaryDirectory() as d:
        journal = ShadowJournal(os.path.join(d, 'pre.sqlite')); journal.save(root)
        for arm in arms:
            base, key = arm.split('_')
            w = journal.load(world_cls=CapBranch)
            assert digest(w.snapshot()) == pre
            w.suppressed_set = SETS['D']
            if key == 'PCAP': w.prophecy_cap = n if cap_override is None else cap_override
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
                        'event_sha256': digest(w.log)}
            if arm == 'natural_D':
                n = w.executed.get('prophecy', 0); out[arm]['prophecy_executed'] = n
            if key == 'PCAP': out[arm]['cap'] = w.prophecy_cap
        journal.close()
    return {'seed': seed, 'eligible': True, 'topology': T.MODE, 'time': t0, 'founder': graft['founder'], 'arms': out}
