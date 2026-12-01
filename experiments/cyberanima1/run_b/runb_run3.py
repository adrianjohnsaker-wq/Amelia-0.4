"""CYBERANIMA-1 run 3: the powered confirmatory test in SPEC_RUN3.md. Live and uncued, dose 1, 128 replicates on new seeds.
  python3 runb_run3.py -> run3_b.json. Raw streams go to the data directory outside the repositories."""
import hashlib, json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import runb_engine as E
from runb_lib import directional_gain, s0, binom_upper

HERE = os.path.dirname(os.path.abspath(__file__))
N = 128


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def job(r):
    sP, sQ = 53001 + 2 * r, 53002 + 2 * r
    res = {'replicate': r, 'hashes': {}}
    runs = {}
    for mode in ('live', 'uncued'):
        R = E.run_dyad(sP, sQ, mode)
        runs[mode] = R
        res[mode] = {'forward': directional_gain(R['tQ'], R['zQ'], R['tP'], R['zP']),
                     'reverse': directional_gain(R['tP'], R['zP'], R['tQ'], R['zQ'])}
        c = R['counts']
        res.setdefault('invariants', {})[mode] = {
            'acts_equal_field_harvest_P': c['acts_P'] == c['field_harvest_P'],
            'acts_equal_field_harvest_Q': c['acts_Q'] == c['field_harvest_Q'],
            'times_nondecreasing': bool(np.all(np.diff(R['tP']) >= 0) and np.all(np.diff(R['tQ']) >= 0)),
            'zones_in_range': bool(R['zP'].min() >= 0 and R['zP'].max() <= 9 and R['zQ'].min() >= 0 and R['zQ'].max() <= 9)}
        res['hashes'][mode] = {x: sha(R[x]) for x in ('tP', 'zP', 'tQ', 'zQ')}
    rng = np.random.default_rng(70000 + r)
    res['S0_live_P'] = s0(runs['live']['zP'], rng)
    return res


def determinism_check():
    a = E.run_dyad(53001, 53002, 'live')
    return {x: sha(a[x]) for x in ('tP', 'zP', 'tQ', 'zQ')}


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(job, range(N)))
    det_again = determinism_check()
    det_pass = det_again == rows[0]['hashes']['live']
    d_fwd = np.array([r['live']['forward']['corrected'] - r['uncued']['forward']['corrected'] for r in rows])
    d_rev = np.array([r['live']['reverse']['corrected'] - r['uncued']['reverse']['corrected'] for r in rows])
    def paired(d):
        n = len(d); sd = d.std(ddof=1); t = d.mean() / (sd / math.sqrt(n))
        return {'mean': float(d.mean()), 'sd': float(sd), 't': float(t), 'one_sided_p_normal': float(0.5 * math.erfc(t / math.sqrt(2))),
                'positive_in': int((d > 0).sum()), 'n': n, 'sign_one_sided_p': binom_upper(int((d > 0).sum()), n, 0.5)}
    fwd = paired(d_fwd); rev = paired(d_rev)
    decision = 'live exceeds uncued on the forward measure at this dose' if (fwd['one_sided_p_normal'] < 0.05 and fwd['mean'] > 0) else 'not established'
    invariants_ok = all(all(v for v in r['invariants'][m].values()) for r in rows for m in ('live', 'uncued'))
    void = (not det_pass) or (not invariants_ok)
    out = {'label': 'RUN 3 (SPEC_RUN3.md): powered confirmatory test; new seeds 53001 + 2r, 53002 + 2r; dose 1',
           'replicates': N, 'primary_forward_live_minus_uncued': fwd, 'secondary_reverse_live_minus_uncued': rev,
           'S0_live_P_pass_count': int(sum(r['S0_live_P']['pass'] for r in rows)),
           'determinism_pass': bool(det_pass), 'invariants_all_pass': bool(invariants_ok),
           'void': bool(void), 'decision': ('VOID' if void else decision), 'rows': rows}
    with open(os.path.join(HERE, 'run3_b.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ('primary_forward_live_minus_uncued', 'secondary_reverse_live_minus_uncued',
                                           'S0_live_P_pass_count', 'determinism_pass', 'invariants_all_pass', 'decision')}, indent=1))
