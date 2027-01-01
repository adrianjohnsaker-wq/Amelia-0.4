"""Audit of a Numogram geotraumatic diagnostic protocol.

Checks (a) the arithmetic, (b) the demon table against the CCRU Matrix
(matrix.json), (c) whether the worked Ballard trace is a legal walk, and
(d) what Amelia's own directed graph does with it.  Stdlib only:
    python3 experiments/geotrauma_diagnostic/run.py
"""
import json
import sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from FullNumogram import FULL_NUMOGRAM_GATES, current_of, gate_number, gate_of, syzygy_of

DEMONS = json.loads((HERE / "matrix.json").read_text())["demons"]
TORQUE = {1, 2, 4, 5, 7, 8}
Z = range(10)

def section(title):
    print("\n## " + title)

def closed_sets(graph):
    """Strongly connected sets that no edge leaves."""
    def reach(a):
        seen, todo = {a}, [a]
        while todo:
            for b in graph[todo.pop()]:
                if b not in seen:
                    seen.add(b); todo.append(b)
        return seen
    r = {z: reach(z) for z in graph}
    return sorted({tuple(sorted(r[z])) for z in graph if all(z in r[y] for y in r[z])})

def paths(start, goal, moves):
    queue = deque([(start, [(None, start)])]); seen = {start}
    while queue:
        z, p = queue.popleft()
        if z == goal:
            return p
        for name, f in moves.items():
            n = f(z)
            if n not in seen:
                seen.add(n); queue.append((n, p + [(name, n)]))
    return None

def show(p):
    if p is None:
        return "NO ROUTE"
    return str(p[0][1]) + "".join(" -[%s]-> %d" % s for s in p[1:])

section("1. Matrix structure")
assert [d["mesh"] for d in DEMONS] == list(range(45))
for d in DEMONS:
    hi, lo = d["net_span"]
    assert d["mesh"] == hi * (hi - 1) // 2 + lo
    expected = ("Chronodemon" if {hi, lo} <= TORQUE else
                "Amphidemon" if {hi, lo} & TORQUE else "Xenodemon")
    assert d["class"] == expected, d
    assert (d["pitch"] == "Null") == (hi + lo == 9), d
print("PASS 45 demons; mesh = hi(hi-1)/2 + lo; Null pitch exactly on the 5 syzygies")
print("PASS classes:", dict(Counter(d["class"] for d in DEMONS)))

section("2. Gates: n -> digital root of 1+...+n")
for z in Z:
    print("  zone %d  Gt-%-2d -> %d" % (z, gate_number(z), gate_of(z)))
gate_graph = {z: [gate_of(z)] for z in Z}
for attractor in closed_sets(gate_graph):
    basin = []
    for z in Z:
        x = z
        for _ in range(10):
            x = gate_of(x)
        if x in attractor:
            basin.append(z)
    print("  attractor %s  basin %s" % (attractor, basin))

section("3. Demon -> gate table supplied, against the CCRU Matrix")
supplied = {(1, 0): 1, (5, 4): 15, (6, 3): 21, (7, 2): 28, (8, 1): 36, (9, 0): 45}
for d in DEMONS:
    key = tuple(d["net_span"])
    if key in supplied:
        ok = any(supplied[key] in v for v in d["gates"].values())
        print("  %-9s %d::%d  supplied Gt-%-2d  source %-32s %s" % (
            d["name"], *key, supplied[key], d["gates"] or "no gate",
            "MATCH" if ok else "NOT IN SOURCE"))

section("4. The moves the CCRU rites actually use")
KINDS = (("syzygy", syzygy_of), ("current", current_of), ("gate", gate_of))
tally, odd = Counter(), []
for d in DEMONS:
    for rite in d["rites"]:
        z = [int(c) for c in rite]
        for a, b in zip(z, z[1:]):
            kinds = [k for k, f in KINDS if f(a) == b]
            if not kinds:
                kinds = ["reverse-" + k for k, f in KINDS if f(b) == a]
            tally[kinds[0] if kinds else "unexplained"] += 1
            if not kinds:
                odd.append((d["name"], rite, a, b))
print("  steps:", dict(tally))
print("  unexplained:", odd or "none")

section("5. The supplied Ballard trace, step by step")
for a, b, claim in ((5, 6, "Gate 15 breaches the Warp"), (6, 7, "drop from Warp to 7"),
                    (7, 8, "7 via Gate 28, then 8"), (8, 9, "Gate 36 to Cthelll")):
    kinds = [k for k, f in KINDS if f(a) == b]
    print("  %d -> %d  %-26s %s" % (a, b, claim, "LEGAL (%s)" % ", ".join(kinds) if kinds else "NO SUCH CHANNEL"))
print("  Gt-28 from zone 7 in fact leads to zone", gate_of(7))

section("6. Legal routes to zone 9 from the symptom zones")
moves = {"gate": gate_of, "current": current_of, "twin": syzygy_of}
for start in (4, 1, 5, 6):
    print("  from %d, gates only:          " % start, show(paths(start, 9, {"gate": gate_of})))
    print("  from %d, gate/current/twin:   " % start, show(paths(start, 9, moves)))
for d in DEMONS:
    for r in d["rites"]:
        if r.startswith("4") and "9" in r:
            print("  CCRU rite from zone 4 to 9: Mesh-%02d %s %s [%s]" % (
                d["mesh"], d["name"], "%d::%d" % tuple(d["net_span"]), r))

section("7. Amelia 0.4 directed graph (FullNumogram.py, 29 gates)")
amelia = {z: [] for z in Z}
for g in FULL_NUMOGRAM_GATES:
    amelia[g["source"]].append(g["target"])
print("  closed sets:", closed_sets(amelia))
for z in (4, 6):
    seen, todo = {z}, [z]
    while todo:
        for b in amelia[todo.pop()]:
            if b not in seen:
                seen.add(b); todo.append(b)
    print("  reachable from %d: %s" % (z, sorted(seen)))
