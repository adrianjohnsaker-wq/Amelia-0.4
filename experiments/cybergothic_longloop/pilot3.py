"""Pilot 3: is the long loop more than a higher S?  For each capture cell, run the loop, compute the time-and-world-averaged mean capture multiplier it realised,
then run the same seeds on the native engine at that fixed exogenous S (no investment cost, no feedback).  Compare survival, births, meltdown share and drawdown."""
import json, lzma, sys, os, statistics as st
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_pilot import run_cell
SEEDS = range(186299901, 186299925)
def job(a): return run_cell(*a)
if __name__ == '__main__':
    cells = [(arm, S0, 0.05, lam, 0.0) for arm in ('canonical', 'open') for S0 in (1.0, 1.2) for lam in (0.01, 0.1)]
    with ProcessPoolExecutor(4) as ex:
        loop = list(ex.map(job, [(*c, s, 1500) for c in cells for s in SEEDS], chunksize=2))
        match = {}
        for c in cells:
            rows = [e for e in loop if (e['arm'], e['S0'], e['LAM']) == (c[0], c[1], c[3])]
            Sm = round(st.mean(st.mean(e['Sz_mean']) for e in rows), 3)       # mean over worlds of the time-mean of the zone-mean capture multiplier
            match[c] = Sm
        ctrl = list(ex.map(job, [(c[0], match[c], 0.0, 0.0, 0.0, s, 1500) for c in cells for s in SEEDS], chunksize=2))
    for r in ctrl: r['matched_from'] = None
    json.dump(dict(cells=[list(c) + [match[c]] for c in cells], loop=loop, matched=ctrl), open('pilot_results/pilot3.json', 'w'))
    def dd(p):
        pk = m = 0
        for x in p:
            pk = max(pk, x); m = max(m, (pk - x) / pk) if pk else m
        return m
    def summ(rows):
        n = len(rows); sv = [e for e in rows if e['survived']]
        return 'surv %.2f births %4.0f melt/death %.2f dd(surv) %.2f' % (len(sv) / n, st.mean(e['births'] for e in rows), sum(e['melt'] for e in rows) / max(1, sum(e['deaths'] for e in rows)), st.mean([dd(e['pops']) for e in sv] or [float('nan')]))
    for c in cells:
        L = [e for e in loop if (e['arm'], e['S0'], e['LAM']) == (c[0], c[1], c[3])]
        M = [e for e in ctrl if (e['arm'], e['S0']) == (c[0], match[c])]
        print(c[0], 'S0', c[1], 'LAM', c[3], '| matched S', match[c], '\n   loop   ', summ(L), '\n   exogen ', summ(M))
