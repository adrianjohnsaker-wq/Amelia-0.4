// POST HOC (8 December 2026, after the registered analysis was read). Descriptive diagnostics on the WHEELER-2 study result.
// Not registered, not a gate, and no part of the reading: none of these is a test of the registration. Run: bun posthoc/posthoc_diagnostics.ts
import { readFileSync } from 'node:fs';
import { ALPHA, mcP, mulberry32, nullSums } from '../wheeler2';

const R = `${import.meta.dir}/../`;
const a = JSON.parse(readFileSync(R + 'results/analysis.json', 'utf8'));
const inc = a.windows.filter((w: any) => w.included);
const x: number[] = inc.map((w: any) => w.zA);
const s: number[] = inc.map((w: any) => (w.choice === 'path' ? 1 : -1));
const steps: number[] = inc.map((w: any) => w.steps);
const n = x.length;
const sum = (v: number[]) => v.reduce((p, c) => p + c, 0);
const T = sum(x.map((v, i) => s[i] * v));

// 1. replicate the registered number
const nullAll = nullSums(x);
console.log(`1. replicated: n=${n} T=${T.toFixed(4)} p=${mcP(nullAll, T).toFixed(6)} (registered T=${a.tests.W2.T.toFixed(4)} p=${a.tests.W2.p.toFixed(6)})`);
const sd0 = Math.sqrt(sum(x.map(v => v * v)));
console.log(`   null SD of T = ${sd0.toFixed(3)}; T/SD = ${(T / sd0).toFixed(3)}`);

// 2. level versus association
const mx = sum(x) / n;
const nP = s.filter(v => v === 1).length;
const nI = n - nP;
console.log(`2. mean zA = ${mx.toFixed(3)}; path ${nP}, interference ${nI}; level part of T = ${(mx * (nP - nI)).toFixed(3)}; covariance part = ${(T - mx * (nP - nI)).toFixed(3)}`);
console.log(`   share of the null variance that is the level: ${((n * mx * mx) / sum(x.map(v => v * v))).toFixed(3)}`);

// 3. influence
const contrib = x.map((v, i) => ({ w: inc[i].w, steps: steps[i], c: s[i] * v, ch: s[i] === 1 ? 'P' : 'I', zA: v }));
const byC = [...contrib].sort((p, q) => q.c - p.c);
console.log('3. largest positive contributions to T:', byC.slice(0, 8).map(c => `w${c.w}(${c.ch},${c.steps}st)=${c.c.toFixed(2)}`).join(' '));
console.log('   most negative contributions to T:', byC.slice(-5).reverse().map(c => `w${c.w}(${c.ch},${c.steps}st)=${c.c.toFixed(2)}`).join(' '));
let Tk = T;
const drop: string[] = [];
byC.slice(0, 5).forEach((c, k) => {
  Tk -= c.c;
  drop.push(`drop top ${k + 1}: T=${Tk.toFixed(2)}`);
});
console.log('   ' + drop.join(' | '));
const loo = contrib.map(c => T - c.c);
console.log(`   leave-one-out T range: ${Math.min(...loo).toFixed(2)} to ${Math.max(...loo).toFixed(2)}`);

// 4. the 29 windows with a full 180 steps (equal length, so no step confound by construction)
const full = inc.map((w: any, i: number) => ({ i, w })).filter((o: any) => o.w.steps === 180);
const xf = full.map((o: any) => x[o.i]);
const sf = full.map((o: any) => s[o.i]);
const Tf = sum(xf.map((v: number, i: number) => sf[i] * v));
const nullF = nullSums(xf);
console.log(`4. full 180-step windows only: n=${xf.length} (path ${sf.filter((v: number) => v === 1).length}) T=${Tf.toFixed(3)} p=${mcP(nullF, Tf).toFixed(4)}; mean zA ${(sum(xf) / xf.length).toFixed(3)}`);

// 5. centred statistic (the variant the registration excluded: no post hoc centring)
const xc = x.map(v => v - mx);
const Tc = sum(xc.map((v, i) => s[i] * v));
const nullC = nullSums(xc);
console.log(`5. centred on the study's own mean (EXCLUDED by the registration): T=${Tc.toFixed(3)} p=${mcP(nullC, Tc).toFixed(4)}`);
const xfc = xf.map((v: number) => v - sum(xf) / xf.length);
const Tfc = sum(xfc.map((v: number, i: number) => sf[i] * v));
console.log(`   centred, full windows only: T=${Tfc.toFixed(3)} p=${mcP(nullSums(xfc), Tfc).toFixed(4)}`);

// 6. power of the registered test on these 44 windows (the calibration was run on 48 centred windows)
function typeI() {
  const rnd = mulberry32(777001);
  let rej = 0;
  for (let k = 0; k < 10000; k++) {
    const sg = x.map(() => (rnd() < 0.5 ? 1 : -1));
    const t = sum(x.map((v, i) => sg[i] * v));
    if (mcP(nullAll, t) <= ALPHA) rej++;
  }
  return rej / 10000;
}
console.log(`6. type I of the registered test on these 44 windows: ${typeI().toFixed(4)}`);
function power(center: number, seed: number) {
  const out: string[] = [];
  [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0].forEach((q, qi) => {
    const rnd = mulberry32(seed + qi);
    const k = Math.round(q * n);
    let hits = 0;
    for (let r = 0; r < 2000; r++) {
      const idx = x.map((_, i) => i);
      for (let i = idx.length - 1; i > 0; i--) {
        const j = Math.floor(rnd() * (i + 1));
        [idx[i], idx[j]] = [idx[j], idx[i]];
      }
      const pl = new Set(idx.slice(0, k));
      const sg = x.map((v, i) => (pl.has(i) ? (v - center >= 0 ? 1 : -1) : rnd() < 0.5 ? 1 : -1));
      const t = sum(x.map((v, i) => sg[i] * v));
      if (mcP(nullAll, t) <= ALPHA) hits++;
    }
    out.push(`${q}:${(hits / 2000).toFixed(3)}`);
  });
  return out.join(' ');
}
console.log(`   power, accord planted as the registered rule (sign of zA, which is almost always +): ${power(0, 880000)}`);
console.log(`   power, accord planted around the study mean (sign of zA - ${mx.toFixed(2)}):        ${power(mx, 890000)}`);
