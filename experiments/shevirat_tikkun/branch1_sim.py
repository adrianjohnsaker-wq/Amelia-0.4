#!/usr/bin/env python3
"""Branch 1: safe graph-code erasure assay for the Shevirah/Tikkun model."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import time
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import minimize_scalar
from scipy.stats import norm, wilcoxon


K_EDGES = [
    (0, 1), (0, 2), (0, 5), (1, 2), (1, 5), (1, 3), (2, 5), (2, 4),
    (4, 3), (3, 5), (3, 6), (4, 5), (4, 7), (5, 6), (5, 8), (5, 7),
    (7, 6), (6, 8), (6, 9), (7, 8), (7, 9), (8, 9),
]
SYZYGY_EDGES = [(0, 9), (1, 8), (2, 7), (3, 6), (4, 5)]
K_LINKS = K_EDGES + SYZYGY_EDGES
DOSES = [4, 8, 12, 16, 24, 28, 32, 36]
MAX_SWEEPS = 64


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def connected(edges: list[tuple[int, int]], n: int = 10) -> bool:
    seen = {0}
    changed = True
    while changed:
        changed = False
        for a, b in edges:
            if a in seen and b not in seen:
                seen.add(b); changed = True
            if b in seen and a not in seen:
                seen.add(a); changed = True
    return len(seen) == n


def degree_matched_random_graph(seed: int) -> list[tuple[int, int]]:
    """100 loopless connected multigraph swaps, retaining the full degree multiset."""
    rng = np.random.Generator(np.random.PCG64(seed ^ 0xA511E9B3))
    base = tuple(sorted(tuple(sorted(e)) for e in K_LINKS))
    for attempt in range(100):
        edges = list(base)
        accepted = 0
        tries = 0
        while accepted < 100 and tries < 10000:
            tries += 1
            i, j = rng.choice(len(edges), size=2, replace=False)
            a, b = edges[int(i)]; c, d = edges[int(j)]
            if rng.integers(2):
                a, b, c, d = a, b, d, c
            cand1, cand2 = tuple(sorted((a, d))), tuple(sorted((c, b)))
            if cand1[0] == cand1[1] or cand2[0] == cand2[1]:
                continue
            proposed = list(edges)
            proposed[int(i)], proposed[int(j)] = cand1, cand2
            if sorted(proposed) == sorted(edges):
                continue
            edges = proposed
            accepted += 1
        if accepted == 100 and connected(edges):
            return list(edges)
    raise RuntimeError(f"could not create connected degree-matched graph for seed={seed}")


def encode_graph(message: np.ndarray, edges: list[tuple[int, int]]) -> np.ndarray:
    parity = np.array([message[a] ^ message[b] for a, b in edges], dtype=np.uint8)
    return np.concatenate([message.astype(np.uint8), parity])


def erased_components_entropy(erased: np.ndarray, edges: list[tuple[int, int]]) -> float:
    ids = np.flatnonzero(erased)
    if len(ids) <= 1:
        return 0.0
    parent = np.arange(37)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = int(parent[x])
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for ei, (a, b) in enumerate(edges):
        tri = [a, b, 10 + ei]
        missing = [i for i in tri if erased[i]]
        for x in missing[1:]:
            union(missing[0], x)
    sizes: dict[int, int] = {}
    for i in ids:
        r = find(int(i))
        sizes[r] = sizes.get(r, 0) + 1
    p = np.array(list(sizes.values()), dtype=float) / len(ids)
    return float(-(p * np.log(p)).sum())


def make_orientation(edges: list[tuple[int, int]]) -> tuple[np.ndarray, list[tuple[int, int, int]]]:
    adj = [[] for _ in range(10)]
    for ei, (a, b) in enumerate(edges):
        adj[a].append(b); adj[b].append(a)
    dist = np.full(10, 99, dtype=int); dist[0] = 0
    q = [0]
    while q:
        node = q.pop(0)
        for nxt in adj[node]:
            if dist[nxt] == 99:
                dist[nxt] = dist[node] + 1; q.append(nxt)
    if np.any(dist == 99):
        raise ValueError("architecture graph disconnected")
    oriented = []
    for ei, (a, b) in enumerate(edges):
        if dist[a] < dist[b] or (dist[a] == dist[b] and a < b):
            parent, child = a, b
        else:
            parent, child = b, a
        oriented.append((parent, child, ei))
    oriented.sort(key=lambda z: (-int(dist[z[1]]), z[2], z[0], z[1]))
    return dist, oriented


def bit_retention(truth: np.ndarray, estimate: np.ndarray) -> float:
    xor = np.bitwise_xor(truth.astype(np.uint8), estimate.astype(np.uint8))
    bad = sum(int(x).bit_count() for x in xor)
    return 1.0 - bad / 80.0


def tikkun_decode(received: np.ndarray, erased0: np.ndarray, edges: list[tuple[int, int]]) -> dict:
    vals = received.copy().astype(np.uint8)
    known = ~erased0.copy()
    dist, oriented = make_orientation(edges)
    trace = []
    reconstruction_updates = 0
    # Sweep order is fixed by the graph: deepest-to-root gather, then root-to-leaf reintegration.
    for sweep in range(1, MAX_SWEEPS + 1):
        before = int(known.sum())
        for parent, child, ei in oriented:
            pidx = 10 + ei
            if not known[pidx] and known[parent] and known[child]:
                vals[pidx] = vals[parent] ^ vals[child]; known[pidx] = True; reconstruction_updates += 1
            if not known[parent] and known[child] and known[pidx]:
                vals[parent] = vals[child] ^ vals[pidx]; known[parent] = True; reconstruction_updates += 1
        for parent, child, ei in reversed(oriented):
            pidx = 10 + ei
            if not known[pidx] and known[parent] and known[child]:
                vals[pidx] = vals[parent] ^ vals[child]; known[pidx] = True; reconstruction_updates += 1
            if not known[child] and known[parent] and known[pidx]:
                vals[child] = vals[parent] ^ vals[pidx]; known[child] = True; reconstruction_updates += 1
        trace.append((vals.copy(), known.copy()))
        if known.all():
            return {"values": vals, "known": known, "rounds": sweep, "censored": False,
                    "trace": trace, "reconstruction_updates": reconstruction_updates}
        if int(known.sum()) == before:
            break
    return {"values": vals, "known": known, "rounds": MAX_SWEEPS, "censored": True,
            "trace": trace, "reconstruction_updates": reconstruction_updates}


def peel_decode(received: np.ndarray, erased0: np.ndarray, edges: list[tuple[int, int]]) -> dict:
    vals = received.copy().astype(np.uint8)
    known = ~erased0.copy()
    trace = []
    reconstruction_updates = 0
    for sweep in range(1, MAX_SWEEPS + 1):
        proposals: dict[int, int] = {}
        for ei, (a, b) in enumerate(edges):
            tri = [a, b, 10 + ei]
            missing = [idx for idx in tri if not known[idx]]
            if len(missing) == 1:
                target = missing[0]
                other = [idx for idx in tri if idx != target]
                proposals[target] = int(vals[other[0]] ^ vals[other[1]])
        if not proposals:
            break
        # Synchronous update after the complete check pass.
        for idx, value in sorted(proposals.items()):
            vals[idx] = value; known[idx] = True
        reconstruction_updates += len(proposals)
        trace.append((vals.copy(), known.copy()))
        if known.all():
            return {"values": vals, "known": known, "rounds": sweep, "censored": False,
                    "trace": trace, "reconstruction_updates": reconstruction_updates}
    return {"values": vals, "known": known, "rounds": MAX_SWEEPS, "censored": True,
            "trace": trace, "reconstruction_updates": reconstruction_updates}


# GF(256), primitive polynomial x^8+x^4+x^3+x^2+1 (0x11d).
GF_EXP = np.zeros(512, dtype=np.uint16)
GF_LOG = np.full(256, -1, dtype=np.int16)
_x = 1
for _i in range(255):
    GF_EXP[_i] = _x; GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
GF_EXP[255:] = GF_EXP[:257]
GF_MUL = np.zeros((256, 256), dtype=np.uint8)
for _a in range(1, 256):
    for _b in range(1, 256):
        GF_MUL[_a, _b] = GF_EXP[int(GF_LOG[_a]) + int(GF_LOG[_b])]


def gf_inv(a: int) -> int:
    if a == 0:
        raise ZeroDivisionError("GF(256) inverse of zero")
    return int(GF_EXP[255 - int(GF_LOG[a])])


def gf_mat_inv(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype=np.uint8).copy()
    n = a.shape[0]
    if a.shape != (n, n):
        raise ValueError("matrix must be square")
    aug = np.concatenate([a, np.eye(n, dtype=np.uint8)], axis=1)
    for col in range(n):
        pivots = np.flatnonzero(aug[col:, col])
        if len(pivots) == 0:
            raise ValueError("singular GF matrix")
        pivot = col + int(pivots[0])
        if pivot != col:
            aug[[col, pivot]] = aug[[pivot, col]]
        scale = gf_inv(int(aug[col, col]))
        aug[col] = GF_MUL[aug[col], scale]
        for row in range(n):
            if row != col and aug[row, col]:
                factor = int(aug[row, col])
                aug[row] ^= GF_MUL[aug[col], factor]
    return aug[:, n:]


def gf_matvec(matrix: np.ndarray, vector: np.ndarray) -> np.ndarray:
    out = np.zeros(matrix.shape[0], dtype=np.uint8)
    for j in range(matrix.shape[1]):
        out ^= GF_MUL[matrix[:, j], int(vector[j])]
    return out


def rs_generator() -> np.ndarray:
    k, n = 10, 37
    v = np.zeros((n, k), dtype=np.uint8)
    for r in range(n):
        x = r
        v[r, 0] = 1
        for c in range(1, k):
            v[r, c] = GF_MUL[int(v[r, c - 1]), x]
    return gf_matmul(v, gf_mat_inv(v[:k]))


def gf_matmul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    out = np.zeros((a.shape[0], b.shape[1]), dtype=np.uint8)
    for k in range(a.shape[1]):
        out ^= GF_MUL[a[:, k][:, None], b[k, :][None, :]]
    return out


RS_G = rs_generator()


def rs_encode(message: np.ndarray) -> np.ndarray:
    return gf_matvec(RS_G, message.astype(np.uint8))


def rs_erasure_decode(received: np.ndarray, erased: np.ndarray) -> tuple[np.ndarray, np.ndarray, bool]:
    survivors = np.flatnonzero(~erased)
    vals = received.copy().astype(np.uint8)
    known = ~erased.copy()
    if len(survivors) < 10:
        return vals, known, False
    take = survivors[:10]
    msg = gf_matvec(gf_mat_inv(RS_G[take]), received[take].astype(np.uint8))
    vals = rs_encode(msg)
    known[:] = True
    return vals, known, True


def bits_of_bytes(x: np.ndarray) -> np.ndarray:
    return np.unpackbits(np.asarray(x, dtype=np.uint8), bitorder="big")


def mi_binary(x: np.ndarray, y: np.ndarray) -> float:
    x = np.asarray(x, dtype=np.uint8); y = np.asarray(y, dtype=np.uint8)
    n = len(x)
    if n == 0:
        return 0.0
    counts = np.array([
        np.sum((x == 0) & (y == 0)), np.sum((x == 0) & (y == 1)),
        np.sum((x == 1) & (y == 0)), np.sum((x == 1) & (y == 1)),
    ], dtype=float).reshape(2, 2) / n
    px = counts.sum(axis=1); py = counts.sum(axis=0)
    value = 0.0
    for i in range(2):
        for j in range(2):
            if counts[i, j] > 0:
                value += counts[i, j] * math.log2(counts[i, j] / (px[i] * py[j]))
    return float(value)


def bitwise_mi(truth: np.ndarray, recovered: np.ndarray) -> float:
    """Mean binary MI across 80 payload bit positions, normalized to [0,1]."""
    xb = np.unpackbits(np.asarray(truth, dtype=np.uint8), axis=1, bitorder="big")
    yb = np.unpackbits(np.asarray(recovered, dtype=np.uint8), axis=1, bitorder="big")
    n = xb.shape[0]
    n00 = np.sum((xb == 0) & (yb == 0), axis=0).astype(float)
    n01 = np.sum((xb == 0) & (yb == 1), axis=0).astype(float)
    n10 = np.sum((xb == 1) & (yb == 0), axis=0).astype(float)
    n11 = np.sum((xb == 1) & (yb == 1), axis=0).astype(float)
    joint = np.stack([n00, n01, n10, n11], axis=0).reshape(2, 2, 80) / n
    px = joint.sum(axis=1); py = joint.sum(axis=0)
    denom = px[:, None, :] * py[None, :, :]
    keep = joint > 0
    terms = np.zeros_like(joint)
    terms[keep] = joint[keep] * np.log2(joint[keep] / denom[keep])
    return float(np.mean(terms.sum(axis=(0, 1))))


def fit_random_intercept(rows: list[dict]) -> dict:
    """Saturated cell-means Gaussian mixed model with a seed random intercept."""
    graph = [r for r in rows if r["decoder"] in ("tikkun", "peeling")]
    cells = [(t, d, dose) for t in ("kabbalah", "random")
             for d in ("tikkun", "peeling") for dose in DOSES]
    cell_ix = {c: i for i, c in enumerate(cells)}
    X = np.zeros((len(graph), len(cells)), dtype=float)
    y = np.zeros(len(graph), dtype=float)
    groups: dict[int, list[int]] = {}
    for i, r in enumerate(graph):
        X[i, cell_ix[(r["topology"], r["decoder"], r["dose"])]] = 1.0
        y[i] = r["rounds"]
        groups.setdefault(int(r["seed"]), []).append(i)

    def apply_rinv(v: np.ndarray, lam: float) -> np.ndarray:
        out = v.copy()
        for idx in groups.values():
            n = len(idx)
            out[idx] -= (lam / (1.0 + lam * n)) * np.sum(v[idx], axis=0)
        return out

    def profile(lam: float, want: bool = False):
        rinv_x = apply_rinv(X, lam)
        rinv_y = apply_rinv(y, lam)
        xtx = X.T @ rinv_x
        try:
            cov0 = np.linalg.inv(xtx)
        except np.linalg.LinAlgError:
            return (1e99, None) if want else 1e99
        beta = cov0 @ (X.T @ rinv_y)
        resid = y - X @ beta
        q = float(resid @ apply_rinv(resid, lam))
        sig2 = max(q / len(y), 1e-12)
        logdet_r = sum(math.log1p(lam * len(idx)) for idx in groups.values())
        n = len(y)
        nll = 0.5 * (n * (math.log(2 * math.pi) + 1 + math.log(sig2)) + logdet_r)
        if want:
            return nll, {"beta": beta, "cov_beta": sig2 * cov0, "sigma2": sig2,
                         "tau2": lam * sig2, "lambda": lam, "cells": cells}
        return nll

    opt = minimize_scalar(profile, bounds=(0.0, 100.0), method="bounded", options={"xatol": 1e-8})
    nll, fit = profile(float(opt.x), want=True)
    if fit is None:
        return {"error": "mixed model singular"}
    estimates = []
    for i, cell in enumerate(fit["cells"]):
        se = math.sqrt(max(0.0, float(fit["cov_beta"][i, i])))
        z = float(fit["beta"][i] / se) if se else None
        estimates.append({"topology": cell[0], "decoder": cell[1], "dose": cell[2],
                          "estimate_rounds": float(fit["beta"][i]), "se": se,
                          "z_vs_zero": z, "p_vs_zero": float(2 * norm.sf(abs(z))) if z is not None else None})
    return {"family": "Gaussian random-intercept model, maximum likelihood, saturated 32 cell means",
            "formula": "rounds ~ topology * decoder * dose + (1|seed)", "dose_categorical": True,
            "n": len(graph), "seed_groups": len(groups), "random_intercept_variance": fit["tau2"],
            "residual_variance": fit["sigma2"], "cell_means": estimates}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/branch1")
    ap.add_argument("--smoke", action="store_true", help="non-confirmatory 3-seed smoke run")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    seed_ids = [900001, 900002, 900003] if args.smoke else list(range(1, 101))
    n_seed = len(seed_ids)
    rows: list[dict] = []
    recovered_cache: dict[tuple[int, int, str, str], np.ndarray] = {}
    trace_cache: dict[tuple[int, int, str, str], list[np.ndarray]] = {}
    truth_cache: dict[int, np.ndarray] = {}
    graph_manifest: dict[str, list[list[int]]] = {}
    for seed in seed_ids:
        rng = np.random.Generator(np.random.PCG64(0x53485652 + seed))
        message = rng.integers(0, 256, 10, dtype=np.uint8)
        truth_cache[seed] = message.copy()
        layout = rng.permutation(37)
        rand_edges = degree_matched_random_graph(seed)
        graph_manifest[str(seed)] = [list(e) for e in rand_edges]
        for dose in DOSES:
            erased = np.zeros(37, dtype=bool)
            erased[layout[:dose]] = True
            overwrite_rng = np.random.Generator(np.random.PCG64(0xE7700000 + seed * 100 + dose))
            overwrite = overwrite_rng.integers(0, 256, dose, dtype=np.uint8)
            for topology, edges in (("kabbalah", K_LINKS), ("random", rand_edges)):
                code = encode_graph(message, edges)
                received = code.copy()
                received[erased] = overwrite
                frag = erased_components_entropy(erased, edges)
                for decoder, fn in (("tikkun", tikkun_decode), ("peeling", peel_decode)):
                    decoder_start = time.perf_counter()
                    result = fn(received, erased, edges)
                    decoder_wall_time = time.perf_counter() - decoder_start
                    estimate = result["values"][:10]
                    trace = result["trace"]
                    rounds95 = None
                    for step, (state, known) in enumerate(trace, start=1):
                        if bit_retention(message, state[:10]) >= 0.95:
                            rounds95 = step; break
                    recovered = np.where(result["known"][:10], estimate, 0).astype(np.uint8)
                    recovered_cache[(seed, dose, topology, decoder)] = recovered.copy()
                    trace_states = [np.where(known[:10], state[:10], 0).astype(np.uint8)
                                    for state, known in result["trace"]]
                    if not trace_states:
                        trace_states = [recovered.copy()]
                    trace_states = trace_states[:MAX_SWEEPS]
                    trace_states.extend([trace_states[-1].copy()] * (MAX_SWEEPS - len(trace_states)))
                    trace_cache[(seed, dose, topology, decoder)] = trace_states
                    residual = (float(np.mean([bool(int(result["values"][a] ^ result["values"][b] ^ result["values"][10 + ei]))
                                               for ei, (a, b) in enumerate(edges)]))
                                if result["known"].all() else None)
                    rows.append({
                        "seed": seed, "dose": dose, "topology": topology, "decoder": decoder,
                        "rounds": result["rounds"], "censored": result["censored"],
                        "rounds_to_95pct_payload_bits": rounds95,
                        "wall_time_seconds": decoder_wall_time,
                        "reconstruction_updates": result["reconstruction_updates"],
                        "bit_retention": bit_retention(message, recovered),
                        "full_state_restored": bool(result["known"].all()),
                        "known_payload_symbols": int(result["known"][:10].sum()),
                        "path_check_residual_fraction": residual,
                        "fragmentation_entropy_nats": frag,
                        "random_graph_sha256": hashlib.sha256(json.dumps(rand_edges).encode()).hexdigest() if topology == "random" else "",
                    })
                # No-repair is retained for each graph architecture.
                for topology, edges in (("kabbalah", K_LINKS), ("random", rand_edges)):
                    frag_no_repair = erased_components_entropy(erased, edges)
                    code = encode_graph(message, edges)
                    received = code.copy(); received[erased] = overwrite
                    no_repair_start = time.perf_counter()
                    val = received.copy(); val[erased] = 0
                    known = ~erased
                    recovered = val[:10].copy()
                    recovered_cache[(seed, dose, topology, "no_repair")] = recovered.copy()
                    success = bool(known.all())
                    rounds = 0; censored = not success
                    recovered = np.where(known[:10], val[:10], 0).astype(np.uint8)
                    no_repair_wall_time = time.perf_counter() - no_repair_start
                    rows.append({
                        "seed": seed, "dose": dose, "topology": topology, "decoder": "no_repair",
                        "rounds": rounds, "censored": censored,
                        "rounds_to_95pct_payload_bits": (0 if bit_retention(message, recovered) >= .95 else None),
                        "wall_time_seconds": no_repair_wall_time, "reconstruction_updates": 0,
                        "bit_retention": bit_retention(message, recovered),
                        "full_state_restored": bool(known.all()),
                        "known_payload_symbols": int(known[:10].sum()),
                        "path_check_residual_fraction": None,
                        "fragmentation_entropy_nats": frag_no_repair,
                        "random_graph_sha256": hashlib.sha256(json.dumps(rand_edges).encode()).hexdigest() if topology == "random" else "",
                    })
                # Architecture-independent systematic RS benchmark.
                rs_code = rs_encode(message)
                rs_received = rs_code.copy(); rs_received[erased] = overwrite
                rs_start = time.perf_counter()
                rs_vals, rs_known, rs_success = rs_erasure_decode(rs_received, erased)
                rs_wall_time = time.perf_counter() - rs_start
                rs_recovered = np.where(rs_known[:10], rs_vals[:10], 0).astype(np.uint8)
                recovered_cache[(seed, dose, "benchmark", "reed_solomon")] = rs_recovered.copy()
                rows.append({
                    "seed": seed, "dose": dose, "topology": "benchmark", "decoder": "reed_solomon",
                    "rounds": 1, "censored": not rs_success,
                    "rounds_to_95pct_payload_bits": (1 if rs_success and bit_retention(message, rs_recovered) >= .95 else None),
                    "wall_time_seconds": rs_wall_time, "reconstruction_updates": None,
                    "bit_retention": bit_retention(message, rs_recovered),
                    "full_state_restored": bool(rs_known.all()),
                    "known_payload_symbols": int(rs_known[:10].sum()),
                    "path_check_residual_fraction": None,
                    "fragmentation_entropy_nats": erased_components_entropy(erased, K_LINKS),
                    "random_graph_sha256": "",
                })

    # Primary contrast at dose 16; paired by seed.
    seed_ids = sorted({r["seed"] for r in rows})
    truth = np.stack([truth_cache[s] for s in seed_ids])
    primary = {}
    dose_summary = {}
    def summarize_mi(dose: int, arm_a: tuple[str, str], arm_b: tuple[str, str], bootstrap_n: int = 10000) -> dict:
        xa = np.stack([recovered_cache[(s, dose, *arm_a)] for s in seed_ids])
        xb = np.stack([recovered_cache[(s, dose, *arm_b)] for s in seed_ids])
        observed_a, observed_b = bitwise_mi(truth, xa), bitwise_mi(truth, xb)
        diff = observed_a - observed_b
        rng = np.random.Generator(np.random.PCG64(0xB0057000 + dose))
        boot = np.empty(bootstrap_n, dtype=float)
        for i in range(bootstrap_n):
            ix = rng.integers(0, len(seed_ids), size=len(seed_ids))
            boot[i] = bitwise_mi(truth[ix], xa[ix]) - bitwise_mi(truth[ix], xb[ix])
        # Paired condition-label permutation within independent seed blocks.
        nperm = 10000
        perm_rng = np.random.Generator(np.random.PCG64(0x9E770000 + dose))
        exceed = 0
        for _ in range(nperm):
            swap = perm_rng.integers(0, 2, size=len(seed_ids), dtype=np.uint8).astype(bool)
            pa = np.where(swap[:, None], xb, xa)
            pb = np.where(swap[:, None], xa, xb)
            pdiff = bitwise_mi(truth, pa) - bitwise_mi(truth, pb)
            exceed += abs(pdiff) >= abs(diff) - 1e-15
        return {"arm_a": arm_a, "arm_b": arm_b, "mi_a": observed_a, "mi_b": observed_b,
                "difference": diff, "ci95_paired_seed_bootstrap": [float(np.quantile(boot,.025)), float(np.quantile(boot,.975))],
                "p_paired_condition_label_permutation": (exceed + 1) / (nperm + 1)}

    primary["bitwise_mi"] = summarize_mi(16, ("kabbalah", "tikkun"), ("random", "tikkun"))
    rows_by_key = {(r["seed"], r["dose"], r["topology"], r["decoder"]): r for r in rows}
    rounds_k = np.array([rows_by_key[(s, 16, "kabbalah", "tikkun")]["rounds"] for s in seed_ids], float)
    rounds_r = np.array([rows_by_key[(s, 16, "random", "tikkun")]["rounds"] for s in seed_ids], float)
    rounds_diff = rounds_k - rounds_r
    rng = np.random.Generator(np.random.PCG64(0xB0057F00))
    rounds_boot = np.array([np.mean(rng.choice(rounds_diff, size=len(rounds_diff), replace=True)) for _ in range(10000)])
    try:
        rounds_p = 1.0 if np.allclose(rounds_diff, 0.0) else float(wilcoxon(rounds_diff).pvalue)
    except ValueError:
        rounds_p = 1.0
    primary["restricted_rounds64"] = {"contrast": "Kabbalah/Tikkun minus random/Tikkun", "dose": 16,
                                      "mean_difference": float(rounds_diff.mean()),
                                      "ci95_paired_seed_bootstrap": [float(np.quantile(rounds_boot,.025)), float(np.quantile(rounds_boot,.975))],
                                      "wilcoxon_p_unadjusted": rounds_p,
                                      "n_paired_seeds": len(rounds_diff),
                                      "interpretation": "unresolved decodes assigned the registered 64-sweep restriction horizon"}
    pvals = {"bitwise_mi": primary["bitwise_mi"]["p_paired_condition_label_permutation"],
             "restricted_rounds64": primary["restricted_rounds64"]["wilcoxon_p_unadjusted"]}
    holm_order = sorted(pvals, key=pvals.get)
    largest = 0.0
    for rank, key in enumerate(holm_order):
        largest = max(largest, min(1.0, pvals[key] * (len(pvals) - rank)))
        primary[key]["p_holm"] = largest

    for dose in DOSES:
        dose_summary[str(dose)] = {
            "K_tikkun_vs_random_tikkun": summarize_mi(dose, ("kabbalah", "tikkun"), ("random", "tikkun"), bootstrap_n=2000),
            "K_peeling_vs_random_peeling": summarize_mi(dose, ("kabbalah", "peeling"), ("random", "peeling"), bootstrap_n=2000),
            "retention_by_arm": {}, "mi95_sweep_by_arm": {}, "mi_curve_by_arm": {}, "work_by_arm": {},
        }
        for key, (topo, dec) in {
            "K_tikkun": ("kabbalah", "tikkun"), "random_tikkun": ("random", "tikkun"),
            "K_peeling": ("kabbalah", "peeling"), "random_peeling": ("random", "peeling"),
            "K_no_repair": ("kabbalah", "no_repair"), "random_no_repair": ("random", "no_repair"),
            "RS": ("benchmark", "reed_solomon"),
        }.items():
            vals = [rows_by_key[(s, dose, topo, dec)]["bit_retention"] for s in seed_ids]
            dose_summary[str(dose)]["retention_by_arm"][key] = float(np.mean(vals))
            work_rows = [rows_by_key[(s, dose, topo, dec)] for s in seed_ids]
            update_counts = [r["reconstruction_updates"] for r in work_rows if r["reconstruction_updates"] is not None]
            dose_summary[str(dose)]["work_by_arm"][key] = {
                "mean_wall_time_seconds": float(np.mean([r["wall_time_seconds"] for r in work_rows])),
                "mean_reconstruction_updates": float(np.mean(update_counts)) if update_counts else None,
                "update_count_semantics": "known symbols reconstructed by graph decoder; not comparable to Reed-Solomon field operations"
            }
            if dec in ("tikkun", "peeling"):
                curve = []
                for sweep in range(MAX_SWEEPS):
                    recovered_at_sweep = np.stack([trace_cache[(s, dose, topo, dec)][sweep] for s in seed_ids])
                    curve.append(bitwise_mi(truth, recovered_at_sweep))
                mi95 = next((i + 1 for i, value in enumerate(curve) if value >= 0.95), None)
            else:
                recovered_at_sweep = np.stack([recovered_cache[(s, dose, topo, dec)] for s in seed_ids])
                curve = [bitwise_mi(truth, recovered_at_sweep)]
                threshold = curve[0] >= 0.95
                mi95 = (0 if dec == "no_repair" else 1) if threshold else None
            dose_summary[str(dose)]["mi95_sweep_by_arm"][key] = mi95
            dose_summary[str(dose)]["mi_curve_by_arm"][key] = curve

    # Eight registered dose-specific paired tests on exact bit retention; Holm correction.
    from scipy.stats import wilcoxon as _wilcoxon
    secondary = []
    for dose in DOSES:
        a = np.array([rows_by_key[(s, dose, "kabbalah", "tikkun")]["bit_retention"] for s in seed_ids])
        b = np.array([rows_by_key[(s, dose, "random", "tikkun")]["bit_retention"] for s in seed_ids])
        diff = a - b
        try: p = 1.0 if np.allclose(diff, 0.0) else float(_wilcoxon(diff).pvalue)
        except ValueError: p = 1.0
        secondary.append({"dose": dose, "mean_difference": float(diff.mean()), "p_unadjusted": p})
    ix_order = sorted(range(len(secondary)), key=lambda i: secondary[i]["p_unadjusted"])
    largest = 0.0
    for rank, ix in enumerate(ix_order):
        largest = max(largest, min(1.0, secondary[ix]["p_unadjusted"] * (len(ix_order) - rank)))
        secondary[ix]["p_holm"] = largest

    model = fit_random_intercept(rows)
    # Stable order for machine-readable raw evidence.
    fields = sorted({k for r in rows for k in r})
    with (out / "trials.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    (out / "random_graphs.json").write_text(json.dumps(graph_manifest, indent=2) + "\n", encoding="utf-8")
    summary = {
        "branch": 1, "protocol_version": "1.4", "confirmatory": not args.smoke,
        "n_paired_seed_blocks": n_seed, "doses": DOSES,
        "primary": primary, "dose_summary": dose_summary, "secondary_bit_retention_tests": secondary,
        "mixed_effects_rounds": model,
        "rs_code": {"field_polynomial": "0x11d", "length": 37, "dimension": 10, "parity_symbols": 27,
                    "systematic": True, "max_erasure_correction": 27},
        "graph_code": {"length": 37, "dimension": 10, "parity_symbols": 27,
                       "edges": len(K_LINKS), "known_location_erasures": True},
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
        "input_sha256": {"script": sha256(Path(__file__)),
                         "preregistration": sha256(Path(__file__).with_name("PREREGISTRATION.md")) if Path(__file__).with_name("PREREGISTRATION.md").exists() else None},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    report = ["# Branch 1 results", "", f"Confirmatory: `{not args.smoke}`; paired seed blocks: {n_seed}.",
              "", "## Registered primary contrast at overflow dose 16", "",
              "| Outcome | Estimate | 95% interval | Raw p | Holm p |", "|---|---:|---:|---:|---:|"]
    m = primary["bitwise_mi"]
    report.append(f"| Bitwise MI difference (K/Tikkun − random/Tikkun) | {m['difference']:.5f} | [{m['ci95_paired_seed_bootstrap'][0]:.5f}, {m['ci95_paired_seed_bootstrap'][1]:.5f}] | {m['p_paired_condition_label_permutation']:.5f} | {m['p_holm']:.5f} |")
    r = primary["restricted_rounds64"]
    report.append(f"| Restricted repair rounds (K/Tikkun − random/Tikkun) | {r['mean_difference']:.5f} | [{r['ci95_paired_seed_bootstrap'][0]:.5f}, {r['ci95_paired_seed_bootstrap'][1]:.5f}] | {r['wilcoxon_p_unadjusted']:.5f} | {r['p_holm']:.5f} |")
    report.extend(["", "## First round at 95% bitwise MI, dose 16", "", "| Arm | Round, or `not_reached` |", "|---|---:|"])
    for arm in ("K_tikkun", "random_tikkun", "K_peeling", "random_peeling", "K_no_repair", "random_no_repair", "RS"):
        value = dose_summary["16"]["mi95_sweep_by_arm"][arm]
        report.append(f"| {arm} | {value if value is not None else 'not_reached'} |")
    report.extend(["", "## Decoder work at dose 16", "", "| Arm | Mean wall time, seconds | Mean graph symbol updates |", "|---|---:|---:|"])
    for arm in ("K_tikkun", "random_tikkun", "K_peeling", "random_peeling", "K_no_repair", "random_no_repair", "RS"):
        work = dose_summary["16"]["work_by_arm"][arm]
        update_value = work["mean_reconstruction_updates"]
        report.append(f"| {arm} | {work['mean_wall_time_seconds']:.8f} | {update_value if update_value is not None else 'not counted for RS'} |")
    report.extend(["", "Unresolved graph decodes receive the registered restricted 64-sweep time and remain unsuccessful. Bitwise MI is the mean mutual information of the 80 corresponding bit pairs, not joint 80-bit MI. Wall time is descriptive within this workflow run. See `summary.json` and `trials.csv` for all arms, doses, and diagnostics.", ""])
    (out / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    checksum_lines = []
    for p in sorted(out.iterdir()):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            checksum_lines.append(f"{sha256(p)}  {p.name}")
    (out / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    print(json.dumps({"confirmatory": not args.smoke, "seeds": n_seed, "primary": primary}, indent=2))


if __name__ == "__main__":
    main()

