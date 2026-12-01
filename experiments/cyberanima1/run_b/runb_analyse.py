"""CYBERANIMA-1 run 2: the decision for the engine test, from the JSON outputs only (SPEC_RUN_B.md sections 4, 5, 9 and
Amendment A1). Writes analysis_b.json. Nothing here is typed by hand: every number is computed from the result files."""
import json, os
import numpy as np
from runb_lib import binom_upper

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name)) as f:
        return json.load(f)


def cls(fwd_flag, rev_flag):
    if fwd_flag and rev_flag:
        return 'mutual'
    if fwd_flag:
        return 'attending other'
    if rev_flag:
        return 'us'
    return 'indifferent other'


def main():
    ctrl = load('positive_control_b.json')
    det = load('determinism_b.json')
    cal = load('calibration_b.json')
    eng = load('engine_b_results.json')
    reps = eng['replicates']
    n = len(reps)
    modes = ['live', 'delayed', 'shuffled', 'uncued']
    controls = ['delayed', 'shuffled', 'uncued']
    fc = {m: [r['modes'][m]['forward']['corrected'] for r in reps] for m in modes}
    ff = {m: [r['modes'][m]['forward']['flagged'] for r in reps] for m in modes}
    rc = {m: [r['modes'][m]['reverse']['corrected'] for r in reps] for m in modes}
    rf = {m: [r['modes'][m]['reverse']['flagged'] for r in reps] for m in modes}

    # Void checks (SPEC section 9 and Amendment A1)
    s0_all = all(r['S0']['P']['pass'] and r['S0']['Q']['pass'] for r in reps)
    mirror_k = sum(r['validity']['mirror_rev']['flagged'] for r in reps)
    noise_f_k = sum(r['validity']['noise_fwd']['flagged'] for r in reps)
    noise_r_k = sum(r['validity']['noise_rev']['flagged'] for r in reps)
    noise_f_ok = binom_upper(noise_f_k, n, 1 / 21) > 0.05
    noise_r_ok = binom_upper(noise_r_k, n, 1 / 21) > 0.05
    invariants_ok = all(all(v for v in inv.values()) for r in reps for inv in r['invariants'].values())
    void_reasons = []
    if not det['pass']:
        void_reasons.append('determinism check failed')
    if not s0_all:
        void_reasons.append('S0 failed in at least one world of at least one replicate')
    if mirror_k < 22:
        void_reasons.append(f'mirror flagged in {mirror_k} of {n} (needs at least 22)')
    if not noise_f_ok:
        void_reasons.append(f'noise flagged in {noise_f_k} of {n} forward (not indifferent)')
    if not noise_r_ok:
        void_reasons.append(f'noise flagged in {noise_r_k} of {n} reverse (not indifferent)')
    if not invariants_ok:
        void_reasons.append('an engine invariant failed')
    void = bool(void_reasons)

    above_all = [fc['live'][i] > max(fc[d][i] for d in controls) for i in range(n)]
    k_above = int(sum(above_all))
    means = {m: float(np.mean(fc[m])) for m in modes}
    live_highest_mean = all(means['live'] > means[d] for d in controls)
    i4 = (not void) and k_above >= 24 and live_highest_mean

    classes = {m: {'attending other': 0, 'us': 0, 'mutual': 0, 'indifferent other': 0} for m in modes}
    for m in modes:
        for i in range(n):
            classes[m][cls(ff[m][i], rf[m][i])] += 1

    out = {
        'verdict': 'VOID: ' + '; '.join(void_reasons) if void else ('I4 coded' if i4 else 'not established (I4 not coded)'),
        'void': void, 'void_reasons': void_reasons, 'I4_coded': bool(i4),
        'replicates': n, 'L_star_intervals': eng['L_star_intervals'],
        'I4': {'live_above_all_three_replicates': k_above, 'needed': 24, 'of': n,
               'null_p_if_1_in_4': binom_upper(k_above, n, 0.25), 'live_mean_highest': bool(live_highest_mean)},
        'forward_means_bits': means,
        'forward_flagged': {m: int(sum(ff[m])) for m in modes},
        'reverse_flagged': {m: int(sum(rf[m])) for m in modes},
        'reverse_means_bits': {m: float(np.mean(rc[m])) for m in modes},
        'classes_by_mode': classes,
        'validity': {'mirror_flagged': mirror_k, 'mirror_needed': 22,
                     'noise_fwd_flagged': noise_f_k, 'noise_fwd_binom_p_vs_1_over_21': binom_upper(noise_f_k, n, 1 / 21),
                     'noise_rev_flagged': noise_r_k, 'noise_rev_binom_p_vs_1_over_21': binom_upper(noise_r_k, n, 1 / 21)},
        'S0_all_pass_both_worlds': bool(s0_all),
        'invariants_all_pass': bool(invariants_ok),
        'determinism_pass': bool(det['pass']),
        'calibration_means_bits': {str(k): v for k, v in cal['per_lag_mean_corrected_bits'].items()},
        'positive_control_pass': bool(ctrl['pass']),
        'positive_control_criteria': ctrl['criteria'],
        'per_replicate_forward_corrected': {m: [round(x, 6) for x in fc[m]] for m in modes},
    }
    with open(os.path.join(HERE, 'analysis_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ('verdict', 'I4', 'forward_means_bits', 'forward_flagged', 'reverse_flagged', 'validity', 'classes_by_mode')}, indent=1))


if __name__ == '__main__':
    main()
