#!/usr/bin/env python3
"""Stage 2b ecology module (uncapped substrate, moderate viability, active a=2).

Environment: a pool of 12 target combinations; 6 are active. A shift replaces
round(magnitude * 6) active targets, sampled without replacement, with targets drawn
from the inactive remainder of the pool. Shifts act on the environment, not on the
substrate's composites.

Schedules: 'none', 'single' (one shift at SHIFT_AT), 'periodic' (every P steps),
'poisson' (per-step probability 1/P, rate-matched to periodic).
"""
import random
import sys
import ndax1c as c

POOL_SIZE = 12
ACTIVE = 6
REPLACE_FRAC = 0.5
SHIFT_AT = 10000
HORIZON = 20000


class World2b(c.World):
    def __init__(self, seed, core, viab_aff=c.VIAB_AFF, viab_act=c.VIAB_ACT, depth_cap=None):
        super().__init__(seed, core, viab_aff, viab_act, depth_cap)
        rp = random.Random(seed * 1000 + 43)
        reserve = [tuple(rp.random() for _ in range(c.D)) for _ in range(POOL_SIZE - ACTIVE)]
        self.pool = list(self.targets) + reserve
        self.active = list(range(ACTIVE))
        self.shift_rng = random.Random(seed * 1000 + 47)
        self.shift_times = []
        self.survival = []      # per shift: (n_flagged, n_useful)

    def targets_now(self):
        return [self.pool[i] for i in self.active]

    def shift(self, t, magnitude=REPLACE_FRAC):
        k = round(magnitude * ACTIVE)
        inactive = [i for i in range(POOL_SIZE) if i not in self.active]
        removed = self.shift_rng.sample(self.active, k)
        added = self.shift_rng.sample(inactive, k)
        new_active = [i for i in self.active if i not in removed] + added
        new_targets = [self.pool[i] for i in new_active]
        # Survival of flagged (viable and novel) composites alive at the shift:
        # fraction still within R_HIT of at least one post-shift active target.
        flagged = [e for e in self.ws if self.flag[e]]
        useful = 0
        for e in flagged:
            f = self.efeat[e]
            if any(c.math.sqrt(sum((a - b) ** 2 for a, b in zip(f, tg))) < c.R_HIT for tg in new_targets):
                useful += 1
        self.survival.append((len(flagged), useful))
        self.active = new_active
        self.shift_times.append(t)


def shift_now(schedule, t, period, rng):
    if schedule == "none":
        return False
    if schedule == "single":
        return t == SHIFT_AT
    if schedule == "periodic":
        return t > 0 and t % period == 0
    if schedule == "poisson":
        return rng.random() < 1.0 / period
    raise ValueError(schedule)


def run_eco(job):
    seed, core, schedule, period = job
    w = World2b(seed, c.build_core(core, seed), c.VIAB_AFF, c.VIAB_ACT, None)
    ar = random.Random(seed * 1000 + 11)
    cr = random.Random(seed * 1000 + 13)
    er = random.Random(seed * 1000 + 53)
    for t in range(HORIZON):
        if shift_now(schedule, t, period, er):
            w.shift(t)
        w.step(t, ar, cr, w.targets_now(), "active", 2.0, 1.0)
    return {
        "seed": seed, "core": core, "schedule": schedule, "period": period,
        "horizon": HORIZON, "shift_times": w.shift_times,
        "survival": w.survival,
        "hit_times": w.hit_times, "accept_times": w.accept_times,
        "syz_times": w.syz_times,
        "ia_count": len(w.ia), "accepts": w.accepts,
    }


if __name__ == "__main__":
    from multiprocessing import Pool
    import json
    start, end, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(s, core, "single", 0) for s in range(start, end) for core in ("true", "shuffled")]
    with Pool(4) as p:
        rows = p.map(run_eco, jobs, chunksize=1)
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print("wrote", len(rows), "to", out)
