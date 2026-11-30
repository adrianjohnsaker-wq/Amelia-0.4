import { outside } from '../../fep.mjs';
// S0 (input order): lag-1 mutual information of the zone stream against 20 shuffles of the same stream, per seed.
const mi = (z) => { const n = z.length - 1, joint = new Map(), a = new Map(), b = new Map();
  for (let i = 0; i < n; i++) { const x = z[i], y = z[i + 1], k = x * 10 + y;
    joint.set(k, (joint.get(k) ?? 0) + 1); a.set(x, (a.get(x) ?? 0) + 1); b.set(y, (b.get(y) ?? 0) + 1); }
  let m = 0; for (const [k, c] of joint) { const x = Math.floor(k / 10), y = k % 10; m += (c / n) * Math.log2((c / n) / ((a.get(x) / n) * (b.get(y) / n))); }
  return m; };
const rng = (seed) => { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const seeds = process.argv.slice(2).map(Number); const out = [];
for (const s of seeds) { const z = outside(s, 6000); const real = mi(z); const r = rng(s ^ 0xC0FFEE); let best = -Infinity;
  for (let j = 0; j < 20; j++) { const w = [...z]; for (let i = w.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [w[i], w[k]] = [w[k], w[i]]; } best = Math.max(best, mi(w)); }
  out.push({ seed: s, realMI: +real.toFixed(4), maxShuffleMI: +best.toFixed(4), passes: real > best }); }
console.log(JSON.stringify(out));
