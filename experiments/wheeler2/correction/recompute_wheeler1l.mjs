// Post hoc recomputation of WHEELER-1L's contrasts with the degenerate windows excluded. Exact sign-flip test as in
// WHEELER-1L's wheeler1l.ts (meet-in-the-middle over all sign patterns). Read-only on the recorded per-window values.
import { readFileSync } from 'node:fs';
const data = JSON.parse(readFileSync(new URL('./wheeler1l_per_window_from_db.json', import.meta.url), 'utf8'));
const W = data.windows;

function sums(xs) {
  const n = xs.length, out = new Float64Array(2 ** n);
  let t = xs.reduce((a, b) => a + b, 0);
  out[0] = t;
  const sgn = new Array(n).fill(1);
  for (let g = 1; g < out.length; g++) {
    let b = 0;
    while (((g >> b) & 1) === 0) b++;
    t -= 2 * sgn[b] * xs[b];
    sgn[b] = -sgn[b];
    out[g] = t;
  }
  return out;
}

/** One-sided exact p = #(sign patterns with sum >= S) / 2^n, by meet-in-the-middle. */
function pUpper(d, S) {
  const h = Math.floor(d.length / 2);
  const L = sums(d.slice(0, h));
  const R = sums(d.slice(h)).sort();
  const eps = 1e-9;
  let count = 0;
  for (let i = 0; i < L.length; i++) {
    const need = S - L[i] - eps;
    let lo = 0, hi = R.length;
    while (lo < hi) { const mid = (lo + hi) >>> 1; if (R[mid] < need) lo = mid + 1; else hi = mid; }
    count += R.length - lo;
  }
  return count / (L.length * R.length);
}

function run(label, included) {
  const n = included.length;
  const A = included.map(w => w.A), B = included.map(w => w.B);
  const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
  const sd = (xs, m) => Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / (xs.length - 1));
  const mA = mean(A), sA = sd(A, mA), mB = mean(B), sB = sd(B, mB);
  const zA = A.map(a => (a - mA) / sA), zB = B.map(b => (b - mB) / sB), D = zA.map((a, i) => a - zB[i]);
  const s = included.map(w => (w.choice === 'path' ? 1 : -1));
  const S1 = s.reduce((acc, v, i) => acc + v * D[i], 0);
  const S2 = s.reduce((acc, v, i) => acc + v * zA[i], 0);
  const S3 = s.reduce((acc, v, i) => acc - v * zB[i], 0);
  const p1 = pUpper(D, S1), p2 = pUpper(zA, S2), p3 = pUpper(zB, S3);
  const ma = mean(A), mb = mean(B);
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < n; i++) { const da = A[i] - ma, db = B[i] - mb; sab += da * db; saa += da * da; sbb += db * db; }
  const r = sab / Math.sqrt(saa * sbb);
  const holmW2 = Math.min(p2, p3) <= 0.025 && p2 <= 0.025; // Holm over W2 and W3 at 0.05: the smaller p must clear 0.025
  return { scenario: label, windows: n, W1_p: +p1.toFixed(6), W2_p: +p2.toFixed(6), W3_p: +p3.toFixed(6), r_A_B: +r.toFixed(3), W2_survives_holm_025: holmW2 };
}

const all = W;
const excl29 = W.filter(w => w.steps > 0);
const degenerate = W.filter(w => w.steps >= 50); // drops windows 28 (15 steps) and 29 (0 steps), both read A = 1
const out = {
  schema: 'WHEELER1L_RECOMPUTE_V1',
  note: 'Post hoc recomputation of a fault correction. Not a registered result. The recorded WHEELER-1L values are in the first row.',
  recorded: data.recorded,
  scenarios: [run('all 48 (as recorded)', all), run('excluding the empty window 29', excl29), run('excluding degenerate windows 28 and 29', degenerate)],
};
console.log(JSON.stringify(out, null, 2));
