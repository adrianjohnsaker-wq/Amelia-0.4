"""Print the result tables of RESULTS.md from results/analysis_*.json and the cap diagnostics (no simulation)."""
import json
A = json.load(open('results/analysis_cap1500.json')); A180 = json.load(open('results/analysis_cap180.json'))
CD = json.load(open('results/cap_diagnostic_1500.json'))['cells']
Ss = A['S_grid']; arms = ['canonical', 'closed', 'open']; names = {'canonical': 'canonical', 'closed': 'random closed', 'open': 'random open'}
f = lambda x, n=3: '-' if x != x or x is None else f'{x:.{n}f}'
print('### Table R1. Survival to t = 300 (96 seeds per cell, cap 1,500) and the transition\n')
print('| S | ' + ' | '.join(names[a] for a in arms) + ' |\n|---|---|---|---|')
for i, S in enumerate(Ss):
    print(f'| {S} | ' + ' | '.join(f"{A['arms'][a]['survival'][i]:.2f}" for a in arms) + ' |')
print('\n| | canonical | random closed | random open |\n|---|---|---|---|')
print('| S50 [95%] | ' + ' | '.join(f"{A['arms'][a]['S50']:.2f} [{A['arms'][a]['S50_ci'][0]:.2f}, {A['arms'][a]['S50_ci'][1]:.2f}]" for a in arms) + ' |')
print('| S10 to S90 (width) | ' + ' | '.join(f"{A['arms'][a]['S10']:.2f} to {A['arms'][a]['S90']:.2f} ({A['arms'][a]['width_S10_S90']:.2f})" for a in arms) + ' |')
print('\n### Table R2. Registered claims (two-sided, Holm at 0.05 over five)\n')
print('| Claim | Estimate [95%] | p | Holm threshold | Supported |\n|---|---|---|---|---|')
lab = {'C1_closed_minus_open': 'C1: S50 closed minus open', 'C2_canonical_minus_closed': 'C2: S50 canonical minus closed'}
for k, v in A['claims'].items():
    h = A['holm'][k]; print(f"| {lab[k]} | {v['estimate']:+.3f} [{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}] | {v['p']:.4f} | {h['threshold']:.4f} | {'yes' if h['supported'] else 'no'} |")
for a in arms:
    t = A['peak_tests'][a]['primary_per_birth']; h = A['holm']['P_' + a]
    print(f"| P_{a}: nu(S*={t['S_star']}) minus nu(S_top={t['S_top']}), per birth | {t['D']:+.3f} [{t['ci'][0]:+.3f}, {t['ci'][1]:+.3f}] | {t['p']:.4f} | {h['threshold']:.4f} | {'yes (monotone)' if h['supported'] and t['D']<0 else ('yes (peaked)' if h['supported'] else 'no')} |")
print('\n### Table R3. Persisting innovations per birth (all surviving worlds, 96 seeds, cap 1,500); worlds that came within 5% of the cap in brackets\n')
print('| S | ' + ' | '.join(names[a] for a in arms) + ' |\n|---|---|---|---|')
for i, S in enumerate(Ss):
    print(f'| {S} | ' + ' | '.join(f"{f(A['arms'][a]['nu_per_birth_all'][i])} ({CD[a][str(S)]['near_cap']})" if CD[a][str(S)]['near_cap'] else f(A['arms'][a]['nu_per_birth_all'][i]) for a in arms) + ' |')
print('\n### Table R4. Secondary: split-sample contrast per living agent, and the cap-180 comparison\n')
print('| Arm | per living agent: D [95%] (S*, S_top) | cap 180: S50 [95%] | cap 180: nu per birth at S = 1.5 / 3.0 |\n|---|---|---|---|')
for a in arms:
    t = A['peak_tests'][a]['secondary_per_living']; v = A180['arms'][a]; i15, i30 = Ss.index(1.5), Ss.index(3.0)
    print(f"| {names[a]} | {t['D']:+.3f} [{t['ci'][0]:+.3f}, {t['ci'][1]:+.3f}] ({t['S_star']}, {t['S_top']}) | {v['S50']:.2f} [{v['S50_ci'][0]:.2f}, {v['S50_ci'][1]:.2f}] | {f(v['nu_per_birth_all'][i15])} / {f(v['nu_per_birth_all'][i30])} |")
c = A180['claims']
print(f"\nCap 180: C1 {c['C1_closed_minus_open']['estimate']:+.3f} [{c['C1_closed_minus_open']['ci'][0]:+.3f}, {c['C1_closed_minus_open']['ci'][1]:+.3f}]; C2 {c['C2_canonical_minus_closed']['estimate']:+.3f} [{c['C2_canonical_minus_closed']['ci'][0]:+.3f}, {c['C2_canonical_minus_closed']['ci'][1]:+.3f}].")
