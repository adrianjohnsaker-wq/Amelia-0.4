"""INTRON-MECH-3 harness: the prophecy mechanism on the R7 graft, hybrid and canonical Numogram.  INTRON-MECH-2's machinery (../cybergothic_intronmech_r7/mech_r7.py,
imported unchanged, with the frozen CAN-2 engine) plus one factor: a set of operations that the graft's founder is not allowed to run after the graft.  The skip is the R4-REP
rule (the operation is skipped when the founder is about to execute it and the interpreter is not already treating the action as a silent no-op) and draws no random number.
Sets:  D      the three dangerous operations (overclock, shrapnel, catastrophe): INTRON-MECH-2's suppressed branch
       DC     D plus the five Chrono operations (freeze, replay, prophecy, delay, recall)
       PROPH  every operation except prophecy: the founder can only prophesy
Arms: {natural graft, forced-active graft} x {D, DC, PROPH}.  The founder is followed for 48 model-time units.  Topology from CG_TOPOLOGY (hybrid | canonical)."""
import copy, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
R7 = os.path.join(HERE, '..', 'cybergothic_intronmech_r7')
sys.path.insert(0, R7); sys.path.insert(0, os.path.join(R7, 'engine'))
import mech_r7 as M7
import topology as T
from experiment import BranchWorld, control_for
from pilot_stop_screen import create_world
from reactor import digest
from shadow_journal import ShadowJournal

DANGEROUS = M7.DANGEROUS
CHRONO = frozenset(('freeze', 'replay', 'prophecy', 'delay', 'recall'))
ALL_OPS = frozenset(('freeze', 'replay', 'prophecy', 'delay', 'recall', 'infect', 'fission', 'scavenge', 'timesplice', 'decoy',
                     'overclock', 'invert', 'shrapnel', 'catastrophe', 'corrupt'))
SETS = {'D': DANGEROUS, 'DC': DANGEROUS | CHRONO, 'PROPH': ALL_OPS - {'prophecy'}}
BASES = ('natural', 'active')
ARMS3 = tuple(f'{b}_{k}' for b in BASES for k in SETS)


class WagerBranch(M7.MechBranch):
    def __init__(self, *a, **k):
        self.suppressed_set = frozenset()
        self.executed = {}
        self.suppressed = {}
        super().__init__(*a, **k)

    def _founder(self, ident):
        c = self.control
        return c is not None and c['fired'] and ident == c['target']

    def execute(self, agent, op, operand):
        if self._founder(agent.ident) and self._silent_id != agent.ident:
            if op in self.suppressed_set:
                self.suppressed[op] = self.suppressed.get(op, 0) + 1
                self.emit('danger_suppressed' if op in DANGEROUS else 'op_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.executed[op] = self.executed.get(op, 0) + 1
        return super().execute(agent, op, operand)


def run_seed(seed, arms=ARMS3):
    screen = create_world(seed, BranchWorld); screen.stop_when_graft = True; screen.advance(until_time=180.)
    if not screen.shadow.grafts:
        return {'seed': seed, 'eligible': False, 'topology': T.MODE}
    graft = copy.deepcopy(screen.shadow.grafts[0]); dispatch = graft['dispatch']
    event = copy.deepcopy(screen.log[graft['event_seq'] - 1]); t0 = dispatch[0]
    root = create_world(seed, WagerBranch); root.pause_serial = dispatch[1]; root.advance(until_time=t0 + 1.)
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
            w = journal.load(world_cls=WagerBranch)
            assert digest(w.snapshot()) == pre
            w.suppressed_set = SETS[key]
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
        journal.close()
    return {'seed': seed, 'eligible': True, 'topology': T.MODE, 'time': t0, 'founder': graft['founder'], 'arms': out}
