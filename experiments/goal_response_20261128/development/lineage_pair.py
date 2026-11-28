"""DEVELOPMENT ONLY (unregistered): a live lineage as in QUATERMASS, built from two 0.4 tensor Numograms.
A is the interface. B is the partner, a second Numogram with its own seed and noise. At every step A's zone is the cue B receives, B answers
with its next zone, and that zone is the cue A receives; so the loop is closed through A's own path, and it never returns to where it began (memory in both).
B holds a private STANCE toward the cue: attend (bias toward A's zone), complement (toward the syzygy 9 - zone), avoid (bias against it), indifferent (none).
Imports the 0.4 Numogram unchanged. The cue is a zone bias in the same field schema the 0.4 encoder produces."""
import os, sys, math, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, REPO)
import Numogram  # noqa: E402

TIME_CIRCUIT = (1, 2, 4, 5, 7, 8)
WARP = (3, 6)
STANCES = ('attend', 'complement', 'avoid', 'indifferent')


def field(bias):
    return {'schema': 'amelia-p3.10-input-field-v1', 'zone_bias': bias, 'input_digest': 'lineage'}


def cue_bias(stance, zone, kappa):
    b = [0.0] * 10
    if stance == 'attend': b[zone] = kappa
    elif stance == 'complement': b[9 - zone] = kappa
    elif stance == 'avoid': b[zone] = -kappa
    return b


def run_pair(seed_a, seed_b, stance, steps, kappa_b, kappa_a, rng, mode='live', rebirth=False):
    """mode: live (B answers A's cue), noise (B is replaced by a uniform random zone), mirror (B is replaced by the zone A has visited most over its last 24 steps)."""
    a = Numogram.TensorBasedNumogramSystem(seed=seed_a, dimension=3)
    b = Numogram.TensorBasedNumogramSystem(seed=seed_b, dimension=3)
    ya = rng.choice(TIME_CIRCUIT); xb = rng.choice(TIME_CIRCUIT); history = collections.deque(maxlen=24)
    rows = []; neutral = field([0.0] * 10)
    for t in range(steps):
        reborn = False
        if rebirth:      # harness rule, declared and logged: a lineage that has entered the Warp is re-seated in a Time-Circuit zone (its tensors and memory stay)
            if ya in WARP: ya = rng.choice(TIME_CIRCUIT); reborn = True
            if xb in WARP: xb = rng.choice(TIME_CIRCUIT); reborn = True
        history.append(ya)
        if mode == 'live':
            ctx_b = field(cue_bias(stance, ya, kappa_b))
            if b.predict_transitions(xb, ctx_b)[1]: ctx_b = neutral       # a cue that would remove every exit is not sent (counted below)
            x = b.transition(xb, ctx_b)['to']
        elif mode == 'noise':
            x = rng.randrange(10)
        else:  # mirror
            counts = collections.Counter(history); top = max(counts.values()); x = min(z for z, c in counts.items() if c == top)
        cue_a = [0.0] * 10; cue_a[x] = kappa_a
        p_cue, fb_a = a.predict_transitions(ya, field(cue_a)); p_neu, _ = a.predict_transitions(ya, neutral)
        if fb_a: cue_a = [0.0] * 10
        y_next = a.transition(ya, field(cue_a))['to']
        rows.append({'t': t, 'Y': ya, 'X': x, 'Yn': y_next, 'pA': [float(v) for v in p_cue.tolist()], 'pA0': [float(v) for v in p_neu.tolist()],
                     'warp_before': ((ya in WARP) or (xb in WARP)) and not rebirth, 'reborn': reborn})
        ya = y_next; xb = x
    return rows


def revisit_drift(rows):
    """The spiral's pitch: for each zone A visits more than once, the L1 distance between A's neutral transition row at one visit and at the next. 0 would be a circle."""
    last = {}; out = []
    for r in rows:
        z = r['Y']
        if z in last: out.append(sum(abs(u - v) for u, v in zip(last[z], r['pA0'])))
        last[z] = r['pA0']
    return out


def entropy(counter):
    n = sum(counter.values()); return -sum(v / n * math.log2(v / n) for v in counter.values() if v)


def cmi(triples):
    """I(X_t ; Y_t | X_{t-1}) in bits, plug-in. triples: (x, y, xprev)."""
    n = len(triples); c3 = collections.Counter(triples); cxz = collections.Counter((x, z) for x, y, z in triples)
    cyz = collections.Counter((y, z) for x, y, z in triples); cz = collections.Counter(z for x, y, z in triples)
    return sum((v / n) * math.log2(v * cz[z] / (cxz[(x, z)] * cyz[(y, z)])) for (x, y, z), v in c3.items())


def corrected(triples, shifts=20):
    """CMI minus the mean over circular shifts of the Y stream (the QUATERMASS surrogate idea), and whether it exceeds every surrogate."""
    xs = [t[0] for t in triples]; ys = [t[1] for t in triples]; zs = [t[2] for t in triples]; n = len(xs)
    g = cmi(list(zip(xs, ys, zs))); sh = []
    for j in range(shifts):
        k = (n // 7 + 211 * (j + 1)) % n
        sh.append(cmi(list(zip(xs, ys[k:] + ys[:k], zs))))
    return g - sum(sh) / len(sh), g > max(sh)


def pooled_triples(episodes, pre_warp_only=True):
    out = []
    for rows in episodes:
        for i in range(1, len(rows)):
            if pre_warp_only and (rows[i]['warp_before'] or rows[i - 1]['warp_before']): continue
            out.append((rows[i]['X'], rows[i]['Y'], rows[i - 1]['X']))
    return out


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; T = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    kb = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35; ka = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
    rng = random.Random(2026); results = {}
    conds = [(s, 'live') for s in STANCES] + [('-', 'mirror'), ('-', 'noise')]
    for stance, mode in conds:
        eps = [run_pair(11000000 + 2 * i, 11000001 + 2 * i, stance, T, kb, ka, rng, mode) for i in range(N)]
        tr = pooled_triples(eps); g, sig = corrected(tr)
        warp_steps = sum(r['warp_before'] for e in eps for r in e) / (N * T)
        h = entropy(collections.Counter(t[0] for t in tr))
        drift = [d for e in eps for d in revisit_drift(e)]
        results[(stance, mode)] = (g, sig, len(tr), warp_steps, h)
        print('%-11s %-7s corrected CMI %+.4f bits  %s  (n=%d pre-Warp steps, %.0f%% of steps after a Warp entry, H(X)=%.2f bits)' %
              (stance, mode, g, 'above every surrogate' if sig else 'not above every surrogate', len(tr), 100 * warp_steps, h) +
              '\n%27s revisit drift of A\'s row: mean %.4f over %d revisits, share of revisits with any drift %.2f' % ('', (sum(drift) / len(drift)) if drift else float('nan'), len(drift), (sum(1 for d in drift if d > 1e-9) / len(drift)) if drift else float('nan')))
