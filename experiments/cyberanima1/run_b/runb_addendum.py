"""EXPLORATORY, POST HOC: writes ADDENDUM_RUN_B.md from the JSON files. Not part of the verdict in RESULTS_RUN_B.md.
Paired and unpaired comparisons, a baseline check against the isolated pair, and the flag counts."""
import json, math, os
import numpy as np
from runb_lib import binom_upper

HERE = os.path.dirname(os.path.abspath(__file__))


def load(n):
    with open(os.path.join(HERE, n)) as f:
        return json.load(f)


def mean_t(x):
    x = np.asarray(x, dtype=float)
    sd = x.std(ddof=1)
    return float(x.mean()), float(x.mean() / (sd / math.sqrt(len(x)))), int((x > 0).sum()), len(x)


def main():
    a = load('analysis_b.json'); e = load('engine_b_results.json'); iso = load('isolated_b.json')
    modes = ['live', 'delayed', 'shuffled', 'uncued']
    C = {m: a['per_replicate_forward_corrected'][m] for m in modes}
    L = ['# CYBERANIMA-1, run 2: exploratory addendum (post hoc)\n',
         'Written from the JSON files after the test result was read. **Not part of the verdict** (`RESULTS_RUN_B.md`). It informs the next design.\n',
         '## A. Forward corrected gain against the isolated pair\n',
         'The isolated pair has no deliveries in either direction, with the test seeds. It is the cleanest null available here.\n',
         '| mode | mean corrected (bits/action) | t vs 0 | replicates > 0 |', '|---|---|---|---|']
    for m in modes:
        mu, t, pos, n = mean_t(C[m])
        L.append(f'| {m} | {mu:+.6f} | {t:+.2f} | {pos}/{n} |')
    mu, t, pos, n = mean_t([r['forward']['corrected'] for r in iso['replicates']])
    L.append(f'| isolated (no deliveries) | {mu:+.6f} | {t:+.2f} | {pos}/{n} |\n')
    L.append('## B. Paired live minus control (forward), the only contrasts the rule is about\n')
    L.append('| contrast | mean difference (bits/action) | t | live higher in |'); L.append('|---|---|---|---|')
    for d in ['delayed', 'shuffled', 'uncued']:
        diff = np.asarray(C['live']) - np.asarray(C[d])
        mu, t, pos, n = mean_t(diff)
        L.append(f'| live minus {d} | {mu:+.6f} | {t:+.2f} | {pos}/{n} |')
    L.append('')
    L.append('## C. Flag counts against the null rate 1/21 (one-sided binomial p, uncorrected)\n')
    L.append('| mode | forward flagged | p | reverse flagged | p |'); L.append('|---|---|---|---|---|')
    for m in modes:
        kf = sum(1 for r in e['replicates'] if r['modes'][m]['forward']['flagged'])
        kr = sum(1 for r in e['replicates'] if r['modes'][m]['reverse']['flagged'])
        n = len(e['replicates'])
        L.append(f'| {m} | {kf}/{n} | {binom_upper(kf, n, 1/21):.3f} | {kr}/{n} | {binom_upper(kr, n, 1/21):.3f} |')
    kf = iso['summary']['forward']['flagged']; kr = iso['summary']['reverse']['flagged']; n = iso['summary']['forward']['of']
    L.append(f'| isolated | {kf}/{n} | {binom_upper(kf, n, 1/21):.3f} | {kr}/{n} | {binom_upper(kr, n, 1/21):.3f} |\n')
    L.append('Eight tests in total (four modes, two directions) plus the isolated pair. The delayed forward count is nominal only: it does not survive a correction for eight tests.\n')
    L.append('## D. Scale of the engine contrast against the synthetic dose sweep\n')
    ctrl = load('positive_control_b.json')
    det = ctrl['detectability_live_fwd']
    det_lines = ', '.join(f"PC {k}: {v['mean_corrected_bits']:+.4f} bits/action ({v['flagged']}/{v['of']} flagged)" for k, v in det.items())
    live_minus_uncued = float(np.mean(np.asarray(C['live']) - np.asarray(C['uncued'])))
    L.append(f'Synthetic dose sweep (live, forward): {det_lines}.\n')
    L.append(f'Engine live minus uncued, forward mean: {live_minus_uncued:+.6f} bits/action. The smallest synthetic dose tested (PC 0.02) gives about {float(det["0.02"]["mean_corrected_bits"]) / live_minus_uncued:.0f} times this contrast. Any engine contingency of the size of the 2% synthetic copy would have been visible in most replicates; the engine\'s contrast is far below that.\n')
    L.append('## E. Design observations (for the next design, not for this verdict)\n')
    L.append('- In every mode, Q\'s corpses still reach P (the pilot\'s `deliver(P, cq)` runs unconditionally). The forward partner may therefore echo Q. The isolated baseline is the reference: the uncued mode sits above it by less than the replicate noise (standard error about 0.00013 for each mean), so the echo is neither established nor ruled out.')
    L.append('- DESIGN.md describes the uncued mode as "P does not receive Q\'s emission, only the reverse". The pilot, and run 2\'s SPEC section 7, cut the P-to-Q deliveries instead (the question is whether Q answers P). The two readings disagree; the next design must choose one and state it.')
    L.append('- The delayed control was meant to be a clean null (lag beyond the window). Its forward count (5 of 32, nominal p about 0.02) suggests it is not; a lag sweep is the next check.')
    out = '\n'.join(L) + '\n'
    with open(os.path.join(HERE, 'ADDENDUM_RUN_B.md'), 'w') as f:
        f.write(out)
    print('written ADDENDUM_RUN_B.md')


if __name__ == '__main__':
    main()
