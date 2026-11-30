import numpy as np
from order_diag import stats
rows = []
for noise in (0.05, 0.2, 0.35, 0.6, 1.0):
    for drift in (0.05, 0.2, 0.5):
        r = stats(noise, drift, 0.42, n_seeds=60)
        rows.append((noise, drift, r))
        print(f"noise {noise:4.2f} drift {drift:4.2f} persist {r['persist']:.3f} distinct {r['distinct']:.2f} order_gap {r['order_gap']:+.4f} se {r['order_gap_se']:.4f}", flush=True)
