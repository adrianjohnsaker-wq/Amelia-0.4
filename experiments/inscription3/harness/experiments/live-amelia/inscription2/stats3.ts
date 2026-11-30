/**
 * INSCRIPTION-3 statistics (REGISTRATION.md, Amendments 4 and 7). The exact one-sided sign-flip test: every one of the 2^n sign patterns
 * is summed afresh (no running total, so no rounding drift), and p is the share of patterns whose sum is at least the observed sum, the
 * observed pattern included. Eighteen states give 2^18 = 262,144 patterns.
 */
export function signFlipExact(x: number[]) {
  const n = x.length;
  if (n < 1 || n > 24) throw new Error(`signFlipExact: n = ${n} is outside the exact range`);
  const obs = x.reduce((a, b) => a + b, 0);
  let k = 0;
  for (let g = 0; g < 2 ** n; g++) {
    let s = 0;
    for (let i = 0; i < n; i++) s += ((g >> i) & 1) === 1 ? -x[i] : x[i];
    if (s >= obs - 1e-9) k++;
  }
  return { mean: obs / n, p: k / 2 ** n, patterns: 2 ** n };
}
