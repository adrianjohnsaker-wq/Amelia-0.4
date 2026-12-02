"""CYBERANIMA-1 run 4: the focus-following measure and its cross-replicate null (SPEC_RUN4.md sections 4 and 5).
Pure numpy. A stream is (k, z, f): the interval index, zone and focus of each field-harvest event of one world."""
import numpy as np

K = 2000
ZONES = 10


def last_focus_matrix(k, z, f, n_int=K):
    """L[k, zone] = the world's last focus in that zone during interval k (-1 if none)."""
    L = -np.ones((n_int, ZONES), dtype=np.int8)
    for kk, zz, ff in zip(np.asarray(k).tolist(), np.asarray(z).tolist(), np.asarray(f).tolist()):
        L[kk, zz] = ff
    return L


def hit_counts(rec, Lp):
    """Recipient events rec = (k, z, f). A hit: the recipient's focus equals the partner's last focus in the same zone
    during the previous interval (k - 1), where the partner harvested that zone."""
    k, z, f = (np.asarray(a) for a in tuple(rec)[:3])   # the engine streams also carry intake, which the measure ignores
    m = k >= 1
    k = k[m] - 1; z = z[m]; f = f[m]
    fz = Lp[k, z].astype(int)
    elig = fz >= 0
    return int(np.sum(elig & (fz == f))), int(np.sum(elig))


def hit_rate(rec, Lp):
    h, n = hit_counts(rec, Lp)
    return h / n if n else float('nan')


def corrected(rec_r, Ls, r):
    """C = observed rate (own partner, replicate r) minus the mean rate against the other replicates' partners (same mode)."""
    h_obs = hit_rate(rec_r, Ls[r])
    nulls = np.array([hit_rate(rec_r, Ls[s]) for s in range(len(Ls)) if s != r])
    return {'observed': float(h_obs), 'null_mean': float(nulls.mean()), 'corrected': float(h_obs - nulls.mean())}


def summarise(x):
    x = np.asarray(x, dtype=float); n = len(x); sd = x.std(ddof=1)
    t = x.mean() / (sd / np.sqrt(n))
    return {'mean': float(x.mean()), 'sd': float(sd), 't': float(t), 'n': n, 'positive_in': int((x > 0).sum())}
