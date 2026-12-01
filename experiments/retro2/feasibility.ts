/**
 * RETRO-2 feasibility (exploratory, synthetic only; not the registered instrument check). Two built Markov references on
 * her ten zones: a reversible one (uniform, detailed balance holds, entropy production 0) and a directed one (a cycle
 * with a forward bias, entropy production known exactly). For the step counts of her live windows it reports: the
 * chi-square symmetry statistic of the pair counts, its critical value from the reversible reference (simulated, fixed),
 * the type I error on fresh reversible sequences, the power on the directed reference, and the plug-in estimate of the
 * entropy production with its bias. No data from her are used.
 *   bun experiments/retro2/feasibility.ts
 */
import { mulberry32 } from '../wheeler2/wheeler2';

const K = 10;

function reversibleKernel(): number[][] {
  return Array.from({ length: K }, () => Array(K).fill(1 / K));
}

function directedKernel(): number[][] {
  const P = Array.from({ length: K }, () => Array(K).fill(0.2 / K));
  for (let i = 0; i < K; i++) {
    P[i][(i + 1) % K] += 0.5;
    P[i][(i - 1 + K) % K] += 0.2;
    P[i][i] += 0.1;
  }
  return P;
}

/** Entropy production per step with the uniform stationary distribution (both kernels are doubly stochastic). */
function entropyProduction(P: number[][]): number {
  let s = 0;
  for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) s += (1 / K) * P[i][j] * Math.log(P[i][j] / P[j][i]);
  return s;
}

function simulate(P: number[][], N: number, rnd: () => number): number[] {
  const seq = new Array<number>(N);
  let x = Math.floor(rnd() * K);
  seq[0] = x;
  for (let t = 1; t < N; t++) {
    const u = rnd();
    let acc = 0;
    let next = K - 1;
    for (let j = 0; j < K; j++) {
      acc += P[x][j];
      if (u < acc) {
        next = j;
        break;
      }
    }
    x = next;
    seq[t] = x;
  }
  return seq;
}

function counts(seq: number[]): number[][] {
  const n = Array.from({ length: K }, () => Array(K).fill(0));
  for (let t = 1; t < seq.length; t++) n[seq[t - 1]][seq[t]]++;
  return n;
}

/** Symmetry of the pair counts: sum over pairs i < j of (n_ij - n_ji)^2 / (n_ij + n_ji). */
function symmetryStatistic(n: number[][]): number {
  let S = 0;
  for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) {
    const m = n[i][j] + n[j][i];
    if (m > 0) S += ((n[i][j] - n[j][i]) ** 2) / m;
  }
  return S;
}

/** Plug-in entropy production of the pair distribution, with add-half smoothing. */
function entropyEstimate(n: number[][]): number {
  const total = n.flat().reduce((a, b) => a + b, 0) + 0.5 * K * K;
  let s = 0;
  for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) {
    const pij = (n[i][j] + 0.5) / total;
    const pji = (n[j][i] + 0.5) / total;
    s += pij * Math.log(pij / pji);
  }
  return s;
}

function quantile(xs: number[], q: number): number {
  const s = [...xs].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.floor(q * s.length))];
}

const REPS = 1000;
const rev = reversibleKernel();
const dir = directedKernel();
const sigmaRev = entropyProduction(rev);
const sigmaDir = entropyProduction(dir);

const rows: Array<Record<string, number | string>> = [];
for (const N of [1560, 9360]) {
  const rndCal = mulberry32(1584500 + N);
  const calS: number[] = [];
  for (let r = 0; r < REPS; r++) calS.push(symmetryStatistic(counts(simulate(rev, N, rndCal))));
  const critical = quantile(calS, 0.95);

  const rndTest = mulberry32(1584600 + N);
  let typeI = 0;
  const revEnt: number[] = [];
  for (let r = 0; r < REPS; r++) {
    const n = counts(simulate(rev, N, rndTest));
    if (symmetryStatistic(n) > critical) typeI++;
    revEnt.push(entropyEstimate(n));
  }

  const rndDir = mulberry32(1584700 + N);
  let power = 0;
  const dirEnt: number[] = [];
  for (let r = 0; r < REPS; r++) {
    const n = counts(simulate(dir, N, rndDir));
    if (symmetryStatistic(n) > critical) power++;
    dirEnt.push(entropyEstimate(n));
  }

  const mean = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length;
  rows.push({
    steps: N,
    chi2_critical_95_from_reversible: critical,
    typeI_on_fresh_reversible: typeI / REPS,
    power_on_directed: power / REPS,
    entropy_true_reversible: sigmaRev,
    entropy_estimate_reversible_mean: mean(revEnt),
    entropy_true_directed: sigmaDir,
    entropy_estimate_directed_mean: mean(dirEnt),
  });
}

console.log(JSON.stringify({ kernels: 'reversible: uniform; directed: 0.5 forward, 0.2 backward, 0.1 stay, 0.2 spread', reps: REPS, rows }, null, 1));

/** A weak tilt: forward 0.1 + t, backward 0.1 - t, stay 0.1, each of the other seven zones 0.1. Uniform stationary. */
function tiltKernel(t: number): number[][] {
  const P = Array.from({ length: K }, () => Array(K).fill(0.1));
  for (let i = 0; i < K; i++) {
    P[i][(i + 1) % K] = 0.1 + t;
    P[i][(i - 1 + K) % K] = 0.1 - t;
    P[i][i] = 0.1;
  }
  return P;
}

const sweep: Array<Record<string, number>> = [];
for (const N of [1560, 9360]) {
  const rndCal = mulberry32(1584500 + N);
  const calS: number[] = [];
  for (let r = 0; r < REPS; r++) calS.push(symmetryStatistic(counts(simulate(rev, N, rndCal))));
  const critical = quantile(calS, 0.95);
  for (const t of [0.01, 0.02, 0.04, 0.06, 0.08]) {
    const kern = tiltKernel(t);
    const rnd = mulberry32(1584800 + N + Math.round(t * 1000));
    let power = 0;
    const est: number[] = [];
    for (let r = 0; r < REPS; r++) {
      const n = counts(simulate(kern, N, rnd));
      if (symmetryStatistic(n) > critical) power++;
      est.push(entropyEstimate(n));
    }
    sweep.push({
      steps: N,
      tilt: t,
      entropy_true: entropyProduction(kern),
      power: power / REPS,
      entropy_estimate_mean: est.reduce((a, b) => a + b, 0) / est.length,
    });
  }
}
console.log(JSON.stringify({ tiltSweep: sweep }, null, 1));
