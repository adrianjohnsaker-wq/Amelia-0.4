"""INTRON-MECH-2 harness (R7 graft, hybrid and canonical Numogram): the frozen CAN-2 branching machinery (engine/, unchanged) plus one factor,
suppression of the founder's dangerous opcodes (overclock, shrapnel, catastrophe) after the graft.

Arms per population: {natural, recipient_active (forced-active)} x {dangerous executed, dangerous suppressed}.  The founder is the host that carries the graft;
it is followed for 48 model-time units.  Suppression is the R4-REP rule: when the founder is about to execute one of the three heat-raising Amphi operations
(and the interpreter is not already treating the action as a silent no-op) the operation is skipped.  It draws no random numbers.
Topology is chosen by the environment variable CG_TOPOLOGY (hybrid | canonical) before import, as in CAN-2."""
import copy, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'engine'))
import topology as T
from experiment import BranchWorld, control_for
from pilot_stop_screen import create_world
from reactor import digest
from shadow_journal import ShadowJournal

DANGEROUS = frozenset(('overclock', 'shrapnel', 'catastrophe'))
ARMS = ('natural_execute', 'natural_suppress', 'active_execute', 'active_suppress')


class MechBranch(BranchWorld):
    def __init__(self, *a, **k):
        self.suppress = False
        self.dangerous_executed = 0
        self.dangerous_suppressed = 0
        super().__init__(*a, **k)

    def execute(self, agent, op, operand):
        c = self.control
        if (c is not None and c['fired'] and agent.ident == c['target'] and self._silent_id != agent.ident and op in DANGEROUS):
            if self.suppress:
                self.dangerous_suppressed += 1
                self.emit('danger_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.dangerous_executed += 1
        return super().execute(agent, op, operand)


def run_seed(seed, arms=ARMS):
    screen = create_world(seed, BranchWorld); screen.stop_when_graft = True; screen.advance(until_time=180.)
    if not screen.shadow.grafts:
        return {'seed': seed, 'eligible': False, 'topology': T.MODE}
    graft = copy.deepcopy(screen.shadow.grafts[0]); dispatch = graft['dispatch']
    event = copy.deepcopy(screen.log[graft['event_seq'] - 1]); t0 = dispatch[0]
    root = create_world(seed, MechBranch); root.pause_serial = dispatch[1]; root.advance(until_time=t0 + 1.)
    if not root.paused or list(root.queue[0]) != dispatch:
        raise AssertionError('could not pause before graft dispatch')
    if root.log != screen.log[:len(root.log)]:
        raise AssertionError('pre-graft replay diverged')
    pre = digest(root.snapshot())
    out = {}
    with tempfile.TemporaryDirectory() as d:
        journal = ShadowJournal(os.path.join(d, 'pre.sqlite')); journal.save(root)
        for arm in arms:
            base, mode = arm.split('_')
            w = journal.load(world_cls=MechBranch)
            assert digest(w.snapshot()) == pre
            w.suppress = (mode == 'suppress')
            w.control = control_for(graft, event, 'natural' if base == 'natural' else 'recipient_active')
            w.advance(until_time=t0 + 48.)
            if not w.control['fired']:
                raise AssertionError('selected intervention did not run')
            founder = graft['founder']
            later = w.log[graft['event_seq']:]
            death = next((e for e in later if e['event'] == 'death' and e['agent'] == founder), None)
            out[arm] = {'survived': int(founder in w.agents), 'death_cause': death['cause'] if death else None,
                        'meltdown': int(bool(death and death['cause'] == 'meltdown')),
                        'dangerous_executed': w.dangerous_executed, 'dangerous_suppressed': w.dangerous_suppressed,
                        'event_sha256': digest(w.log)}
        journal.close()
    return {'seed': seed, 'eligible': True, 'topology': T.MODE, 'time': t0, 'founder': graft['founder'], 'arms': out}
