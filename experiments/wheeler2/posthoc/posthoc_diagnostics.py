"""POST HOC (8 December 2026, after the registered analysis was read): descriptive diagnostics on the WHEELER-2 study windows.
Not registered, not a gate, no part of the reading. Run: python3 -I posthoc/posthoc_diagnostics.py"""
import json, math, os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
a = json.load(open(R + "results/analysis.json"))
st = json.load(open(R + "data/study-2026-12-02T00-to-2026-12-08T00.json"))
cal = json.load(open(R + "data/calibration-2026-11-12T18-to-2026-11-18T18.json"))
ref = a["reference"]
paths = {x["w"]: x["path"] for x in st["windows"]}
cpaths = {x["w"]: x["path"] for x in cal["windows"]}


def syz(z):
    return min(z, 9 - z)


def runs(p):
    q = [syz(int(c)) for c in p]
    return 1 + sum(1 for i in range(1, len(q)) if q[i] != q[i - 1])


def distinct(p):
    return len({syz(int(c)) for c in p})


def A_of(p):
    n = len(p)
    occ = [0] * 5
    for c in p:
        occ[syz(int(c))] += 1
    H = -sum((o / n) * math.log(o / n) for o in occ if o)
    return 1 - H / math.log(5)


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((t - m) ** 2 for t in v) / (len(v) - 1))


def corr(u, v):
    mu, mv = mean(u), mean(v)
    suv = sum((p - mu) * (q - mv) for p, q in zip(u, v))
    return suv / math.sqrt(sum((p - mu) ** 2 for p in u) * sum((q - mv) ** 2 for q in v))


def partial(r_ab, r_ac, r_bc):
    return (r_ab - r_ac * r_bc) / math.sqrt((1 - r_ac**2) * (1 - r_bc**2))


inc = [w for w in a["windows"] if w["included"]]
A = [w["A"] for w in inc]
S = [w["steps"] for w in inc]
Rn = [runs(paths[w["w"]]) for w in inc]
D = [distinct(paths[w["w"]]) for w in inc]

print("STUDY, 44 included windows")
print(f"  mean A {mean(A):.4f}  SD A {sd(A):.4f}   (calibration reference: mean {ref['meanA']:.4f}, SD {ref['sdA']:.4f})")
print(f"  r(A, steps) = {corr(A, S):+.3f}   (calibration -0.327)")
r_as, r_ar, r_rs = corr(A, S), corr(A, Rn), corr(Rn, S)
print(f"  r(A, syzygy-runs) = {r_ar:+.3f};  r(runs, steps) = {r_rs:+.3f};  partial r(A, runs | steps) = {partial(r_ar, r_as, r_rs):+.3f}")
print(f"  r(A, distinct syzygies visited) = {corr(A, D):+.3f}")
# slope of A on steps in the study, against the calibration fit
n = len(S)
mx, my = mean(S), mean(A)
b = sum((s - mx) * (t - my) for s, t in zip(S, A)) / sum((s - mx) ** 2 for s in S)
print(f"  OLS slope of A on steps: study {b:+.5f} per step; calibration fit {a['adjustment']['b']:+.5f} per step")
full = [w for w in inc if w["steps"] == 180]
print(f"  windows with exactly 180 steps: {len(full)}; their mean A {mean([w['A'] for w in full]):.4f}, SD {sd([w['A'] for w in full]):.4f}")
print(f"  calibration fit predicts A = {a['adjustment']['a'] + a['adjustment']['b'] * 180:.4f} at 180 steps; residual SD {a['adjustment']['sd']:.4f}")

# the same syzygy-runs diagnostics on the calibration windows
cA = [A_of(p) for p in cpaths.values()]
cS = [len(p) for p in cpaths.values()]
cR = [runs(p) for p in cpaths.values()]
cr_as, cr_ar, cr_rs = corr(cA, cS), corr(cA, cR), corr(cR, cS)
print("CALIBRATION, 48 windows")
print(f"  r(A, steps) = {cr_as:+.3f}; r(A, runs) = {cr_ar:+.3f}; r(runs, steps) = {cr_rs:+.3f}; partial r(A, runs | steps) = {partial(cr_ar, cr_as, cr_rs):+.3f}")
print(f"  mean syzygy-runs per window: calibration {mean(cR):.1f} (mean steps {mean(cS):.0f}); study 180-step windows {mean([runs(paths[w['w']]) for w in full]):.1f}")

# the choice split
P = [w for w in inc if w["choice"] == "path"]
I = [w for w in inc if w["choice"] == "interference"]
dA = mean([w["A"] for w in P]) - mean([w["A"] for w in I])
se = math.sqrt(sd([w["A"] for w in P]) ** 2 / len(P) + sd([w["A"] for w in I]) ** 2 / len(I))
print("PATH vs INTERFERENCE windows")
print(f"  mean A: path {mean([w['A'] for w in P]):.4f} (n={len(P)}, SD {sd([w['A'] for w in P]):.4f}); interference {mean([w['A'] for w in I]):.4f} (n={len(I)}, SD {sd([w['A'] for w in I]):.4f})")
print(f"  difference {dA:+.4f} in A = {dA / ref['sdA']:+.2f} reference SDs; Welch SE {se:.4f}; t = {dA / se:.2f}; approx 95% CI {dA - 2.02 * se:+.3f} to {dA + 2.02 * se:+.3f}")
print(f"  mean steps: path {mean([w['steps'] for w in P]):.0f}, interference {mean([w['steps'] for w in I]):.0f}; windows under 131 steps: path {sum(w['steps'] < 131 for w in P)}, interference {sum(w['steps'] < 131 for w in I)}")
Pf = [w["A"] for w in full if w["choice"] == "path"]
If = [w["A"] for w in full if w["choice"] == "interference"]
print(f"  full 180-step windows only: path n={len(Pf)} mean A {mean(Pf):.4f}; interference n={len(If)} mean A {mean(If):.4f}; difference {mean(Pf) - mean(If):+.4f}")
# B by choice
PB = [w["B"] for w in P]
IB = [w["B"] for w in I]
print(f"  mean B: path {mean(PB):.4f}, interference {mean(IB):.4f}; difference (interference - path) {mean(IB) - mean(PB):+.4f} = {(mean(IB) - mean(PB)) / ref['sdB']:+.2f} reference SDs of B")
print(f"  mean B in the study {mean([w['B'] for w in inc]):.4f} (reference {ref['meanB']:.4f})")

# a plain sign check on the S0 sequence and the choices
ch = [1 if w["choice"] == "path" else -1 for w in a["windows"]]
print(f"CHOICES over all 48: path {sum(1 for c in ch if c == 1)}; longest run {max(len(list(g)) for _, g in __import__('itertools').groupby(ch))}")
