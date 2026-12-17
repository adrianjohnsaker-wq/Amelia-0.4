"""MUT-1 harness: MutWorld (frozen, imported unchanged) plus read-only instrumentation.

The only addition is `emit`, which keeps (a) each agent's last two executed opcodes and the set of distinct executed opcode
trigrams seen so far in the world, and (b) a checkpoint at post-founding births 5, 10 and every CHECK of them (the engine's own 'birth' counter includes the founders) holding the cumulative number of distinct trigrams,
the opcode histogram of the 45-entry matrix and the cumulative mutation / meltdown / death counts.  emit draws no random numbers,
so the dynamics are exactly MutWorld's (regress_mut1.py checks this).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_mutation'))
from mut_world import MutWorld, Config, Entropy, LE, T, GC     # frozen harnesses, unchanged
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
import confirm as C                                            # frozen SOLAR-1 runner: graph_for and constants

OPS = LE.OPS
OPI = {o: i for i, o in enumerate(OPS)}
TRI_MAX = 300
CHECK = 25          # checkpoint every CHECK post-founding births (and at post-founding births 5 and 10)


def matrix_hist(matrix):
    h = [0] * len(OPS)
    for op in matrix:
        h[OPI[op]] += 1
    return h


class TriWorld(MutWorld):
    def __init__(self, *a, **kw):
        self.last2 = {}
        self.tri = set()
        self.gated = 0            # f-gated mutation events: background/furnace genome mutations + opcode rewrites (volume for the matched control)
        self.shrapnel_g = 0       # genome mutations caused by the shrapnel opcode (not f-gated)
        self.tri_by_birth = []    # cumulative distinct trigrams just after post-founding birth 1, 2, ..., TRI_MAX
        self.checks = []          # one per CHECK births
        self.founding_hist = None
        super().__init__(*a, **kw)
        self.founding_hist = matrix_hist(self.matrix)

    def emit(self, event, **d):
        super().emit(event, **d)
        if event == 'execute':
            a = d['agent']
            p = self.last2.get(a)
            op = OPI[d['opcode']]
            if p is None:
                self.last2[a] = (None, op)
            else:
                if p[0] is not None:
                    self.tri.add((p[0], p[1], op))
                self.last2[a] = (p[1], op)
        elif event == 'genome_mutation':
            if d.get('reason') == 'shrapnel':
                self.shrapnel_g += 1
            else:
                self.gated += 1
        elif event == 'opcode_mutation':
            self.gated += 1
        elif event == 'birth':
            b = self.cnt['birth'] - self.cfg.initial_agents       # post-founding births
            if 0 < b <= TRI_MAX:
                self.tri_by_birth.append(len(self.tri))
            if b > 0 and (b % CHECK == 0 or b in (5, 10)):
                self.checks.append(dict(births=b, t=round(self.now, 4), tri=len(self.tri),
                                        hist=matrix_hist(self.matrix), gmut=self.cnt['genome_mutation'],
                                        omut=self.cnt['opcode_mutation'], melt=self.cnt['meltdown'],
                                        deaths=self.cnt['death'], actions=self.actions))
