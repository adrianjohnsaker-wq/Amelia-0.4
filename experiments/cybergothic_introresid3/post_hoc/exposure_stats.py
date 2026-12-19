"""Exploratory: seed-cluster bootstrap (20,000 resamples, fixed seed) of the exposure decomposition, from exposure_audit_rows.json."""
import json, random
d = json.load(open('exposure_audit_rows.json'))['rows']; seeds = sorted(d)
def stat(arm, ss):
    A = S = P = PR = F = 0
    for s in ss:
        a = d[s][arm]; F += a['forecasts']
        for silent, op, cf, dg in a['rows']:
            A += 1; S += silent; P += op == 'prophecy'; PR += (op == 'prophecy' and not silent)
    return A, S, P, PR, F
def block(arm_i, arm_r, ss):
    Ai, Si, Pi, PRi, Fi = stat(arm_i, ss); Ar, Sr, Pr, PRr, Fr = stat(arm_r, ss)
    return {'silent_share_i': Si/Ai, 'silent_share_r': Sr/Ar, 'nonsilent_ratio': (Ar-Sr)/(Ai-Si),
            'prop_share_i': Pi/Ai, 'prop_share_r': Pr/Ar, 'prop_share_diff': Pr/Ar - Pi/Ai,
            'run_ratio': PRr/PRi, 'runs_i': PRi, 'runs_r': PRr,
            'run_per_nonsilent_i': PRi/(Ai-Si), 'run_per_nonsilent_r': PRr/(Ar-Sr),
            'run_per_nonsilent_diff': PRr/(Ar-Sr) - PRi/(Ai-Si),
            'forecast_per_run_i': Fi/PRi, 'forecast_per_run_r': Fr/PRr}
rng = random.Random(20261219)
for arm_i, arm_r in (('intact_PROPH', 'ruptured_PROPH'), ('intact_CONLY', 'ruptured_CONLY')):
    pt = block(arm_i, arm_r, seeds); keys = list(pt); boots = {k: [] for k in keys}
    for _ in range(20000):
        ss = [rng.choice(seeds) for _ in seeds]; b = block(arm_i, arm_r, ss)
        for k in keys: boots[k].append(b[k])
    print(arm_i, '->', arm_r)
    for k in keys:
        v = sorted(boots[k]); print(f'  {k:26s} {pt[k]:8.4f}  [{v[500]:.4f}, {v[19499]:.4f}]')
