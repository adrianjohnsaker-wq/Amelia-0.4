import sys, time, json
sys.path.insert(0, '.')
import ledger_world as LW
t = time.time()
for sch in ('P2', 'STABLE'):
    for seed in (1, 2, 3):
        w = LW.run(seed, sch, 0); o = LW.summarise(w)
        print(sch, seed, 'living', o['living'], 'fission', o['fission_births'], 'net sink/1000 %.1f' % o['net_sink_per_1000'], {k: round(v, 1) for k, v in o['sink_per_1000'].items()}, 'posE %.2f' % o['mean_positive_energy'])
print(round(time.time() - t))
