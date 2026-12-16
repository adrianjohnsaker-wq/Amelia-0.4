"""Print the pilot tables from the saved pilot JSON files (no new simulation)."""
import json, statistics as st, sys
def m(rs, k):
    v = [r[k] for r in rs if r.get(k) is not None]
    return st.mean(v) if v else float('nan')
def dd(p):
    pk = best = 0
    for x in p:
        pk = max(pk, x)
        if pk > 20: best = max(best, (pk - x) / pk)
    return best
p2 = json.load(open('pilot_results/pilot2.json')); p3 = json.load(open('pilot_results/pilot3_cap.json')); tw = json.load(open('pilot_results/pilot3_twin.json'))
arms = ['canonical', 'closed', 'open']
print('## Table P1. Survival to t=300 by solar influx S (pooled over g in {0,.15,.5,1.5,4}; cap 180; 12 seeds x 5 g = 60 runs per cell)\n')
print('| S | canonical | closed random | open random (1 Warp exit) |\n|---|---|---|---|')
for S in sorted({r['S'] for r in p2}):
    row = []
    for a in arms:
        rs = [r for r in p2 if r['arm'] == a and r['S'] == S]
        row.append(f"{sum(not r['ext'] for r in rs) / len(rs):.2f}")
    print(f'| {S} | ' + ' | '.join(row) + ' |')
print('\n## Table P2. Population cap 1,500 (8 seeds per cell): mean living agents at t=300, persisting new genomes (first seen at t>=100 and alive at 300), per living agent, and share of deaths that were meltdowns\n')
print('| arm | S | g | survived | living | persisting | per living | meltdown share |\n|---|---|---|---|---|---|---|---|')
for a in arms:
    for S in [1.0, 1.3, 1.6, 2.0, 3.0, 5.0]:
        for g in (0.15, 1.5):
            rs = [r for r in p3 if r['arm'] == a and r['S'] == S and r['g'] == g]
            sv = [r for r in rs if not r['ext']]
            pr = st.mean(r['genomes_new_late_persisting'] / max(1, r['alive']) for r in sv) if sv else float('nan')
            print(f"| {a} | {S} | {g} | {len(sv)}/{len(rs)} | {m(rs,'alive'):.0f} | {m(sv,'genomes_new_late_persisting'):.0f} | {pr:.2f} | {m(rs,'melt')/max(1,m(rs,'deaths')):.2f} |")
print('\n## Table P3. Fluctuation near the transition (cap 1,500, g=0.15): coefficient of variation of living agents at t=300 across 8 seeds, and mean largest peak-to-trough fall of the population\n')
print('| arm | S | CV(living) | mean max fall |\n|---|---|---|---|')
for a in arms:
    for S in [1.0, 1.3, 1.6, 2.0, 3.0]:
        rs = [r for r in p3 if r['arm'] == a and r['S'] == S and r['g'] == 0.15]
        al = [r['alive'] for r in rs]
        print(f"| {a} | {S} | {st.pstdev(al)/max(1e-9,st.mean(al)):.2f} | {st.mean(dd(r['pops']) for r in rs):.2f} |")
print('\n## Table P4. Twin divergence (one genome digit changed at t=100; g=0.15; 12 seeds): runs whose genome sets differ by Jaccard distance > 0.5 within 60 time units\n')
print('| arm | S | diverged | median time to > 0.5 |\n|---|---|---|---|')
for a in arms:
    for S in [1.0, 1.2, 1.4, 1.6, 1.8, 2.2, 3.0]:
        rs = [r for r in tw if r['arm'] == a and r['S'] == S and r['d'] is not None]
        ts = [next((5 * (i + 1) for i, x in enumerate(r['d']) if x > 0.5), None) for r in rs]
        dv = [t for t in ts if t is not None]
        print(f"| {a} | {S} | {len(dv)}/{len(rs)} | {st.median(dv) if dv else '-'} |")
