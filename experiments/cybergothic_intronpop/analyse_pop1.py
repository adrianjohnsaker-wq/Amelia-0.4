"""Analysis for INTRON-POP-1 (see REGISTRATION.md).  Seed-cluster bootstrap, 20,000 resamples (one resampling of seeds shared by all contrasts); labels intron-pop-1-v1-hybrid and intron-pop-1-v1-canonical (one analysis per topology, the label passed on the command line).  All at 240 units.
A_k(arm)   = living agents of active-founder lineages / number of active founders (36 - 9k);   Sil_k(arm) = living agents of silent-founder lineages / (9k);   L(arm) = living agents.
Spillover S(arm3, arm0) = A_3(arm3) - A_0(arm0), in descendants per active founder.
Holm step-down at 0.05 over ten, two-sided:
  P1 spillover                        A_3(s3) - A_0(s0)
  P2 dose                             A_3(s3) - A_1(s1)
  P3 free-riding                      A_3(s3) - Sil_3(s3)
  P4 peer-directed actions carry it   A_3(s3) - A_3(peer3)
  P5 prophecy capture carries it      A_3(s3) - A_3(cap3)
  P6 both carry it                    A_3(s3) - A_3(part3)
  P7 density carries it               S(s3, s0) - S(d3, d0)
  P8 all three carry it               S(s3, s0) - S(partd3, d0)
  P9 active owners' capture carries it   A_3(s3) - A_3(capA3)   (active owners barred from taking from silent donors)
  P10 silent owners' capture carries it  A_3(s3) - A_3(capS3)   (silent owners barred from taking from active donors)
Interval claims (not Holm-tested): I1 linearity   L(s2) - (L(s0) + L(s4))/2 inside +-5 living hosts;
  I2 closure   S(partd3, d0) inside +-0.25 descendants per active founder (and, reported, the same for S(part3, s0), S(d3, d0), S(peer3, s0), S(cap3, s0)).
Secondary, untested: living, silent- and active-lineage counts, births, meltdowns and failed-prophecy deaths by arm at 60, 120, 180, 240."""
import argparse, json, lzma, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from analyse import rng_for, holm
B = 20000
ARMS = ('s0', 's1', 's2', 's3', 's4', 'peer3', 'cap3', 'capA3', 'capS3', 'part3', 'd0', 'd3', 'partd3')
SH = {'s0': 0, 's1': 1, 's2': 2, 's3': 3, 's4': 4, 'peer3': 3, 'cap3': 3, 'capA3': 3, 'capS3': 3, 'part3': 3, 'd0': 0, 'd3': 3, 'partd3': 3}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('results'); ap.add_argument('--out'); ap.add_argument('--label', default='intron-pop-1-v1'); a = ap.parse_args()
    rows = json.loads(lzma.decompress(open(a.results, 'rb').read())); n = len(rows)
    X = lambda arm, t, k: np.array([r['arms'][arm][t][k] for r in rows], float)
    Lv = lambda arm, t='240': X(arm, t, 'living')
    A = lambda arm, t='240': X(arm, t, 'active_lineage') / (36 - 9 * SH[arm])
    Sl = lambda arm, t='240': X(arm, t, 'silent_lineage') / (9 * SH[arm])
    spill = lambda arm, arm0='s0': A(arm) - A(arm0)
    holm_stats = {'P1_spillover': A('s3') - A('s0'), 'P2_dose': A('s3') - A('s1'), 'P3_freeriding': A('s3') - Sl('s3'),
                  'P4_peer': A('s3') - A('peer3'), 'P5_capture': A('s3') - A('cap3'), 'P6_both': A('s3') - A('part3'),
                  'P7_density': spill('s3') - spill('d3', 'd0'), 'P8_all': spill('s3') - spill('partd3', 'd0'),
                  'P9_active_owners': A('s3') - A('capA3'), 'P10_silent_owners': A('s3') - A('capS3')}
    other = {'I1_linearity_living': Lv('s2') - (Lv('s0') + Lv('s4')) / 2,
             'S_part3': spill('part3'), 'S_peer3': spill('peer3'), 'S_cap3': spill('cap3'), 'S_capA3': spill('capA3'), 'S_capS3': spill('capS3'), 'S_d3_d0': spill('d3', 'd0'), 'S_partd3_d0': spill('partd3', 'd0'),
             'S_s3_s0_120': A('s3', '120') - A('s0', '120'), 'S_s3_s0_60': A('s3', '60') - A('s0', '60'),
             'living_s3_minus_s0': Lv('s3') - Lv('s0'), 'living_s4_minus_s0': Lv('s4') - Lv('s0'), 'living_d0_minus_s0': Lv('d0') - Lv('s0'),
             'living_partd3_minus_s3': Lv('partd3') - Lv('s3'), 'births_s3_minus_s0': X('s3', '240', 'births') - X('s0', '240', 'births'),
             'failed_prophecy_s3_minus_s0': X('s3', '240', 'failed_prophecy') - X('s0', '240', 'failed_prophecy'), 'meltdowns_s3_minus_s0': X('s3', '240', 'meltdowns') - X('s0', '240', 'meltdowns')}
    rng = rng_for(a.label); idxs = [rng.integers(0, n, n) for _ in range(B)]
    out = dict(seeds=n, contrasts={}, arm_means={})
    for k, v in {**holm_stats, **other}.items():
        d = np.array([v[i].mean() for i in idxs]); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
        out['contrasts'][k] = dict(estimate=float(v.mean()), ci=[lo, hi], inside_pm5=bool(lo > -5 and hi < 5), inside_pm025=bool(lo > -0.25 and hi < 0.25),
                                   p=float(min(1., 2 * (min((d <= 0).sum(), (d >= 0).sum()) + 1) / (B + 1))))
    for arm in ARMS:
        out['arm_means'][arm] = {t: {k: float(X(arm, t, k).mean()) for k in ('living', 'silent_lineage', 'active_lineage', 'births', 'meltdowns', 'failed_prophecy', 'actions')} for t in ('60', '120', '180', '240')}
        out['arm_means'][arm]['extinct_by_240'] = int((Lv(arm) == 0).sum())
    out['holm'] = holm({k.split('_')[0]: out['contrasts'][k]['p'] for k in holm_stats})
    text = json.dumps(out, indent=1, sort_keys=True)
    if a.out: open(a.out, 'w').write(text + '\n')
    else: print(text)

if __name__ == '__main__': main()
