// The linguistic encounter for one chat message: A1Z26 word reduction, as the Outside ingress does for headlines.
const root = n => n === 0 ? 0 : (n - 1) % 9 + 1;

export function reduce(text) {
  const clean = String(text).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z]+/g, ' ').trim();
  if (!clean) return null;
  const words = clean.split(' ').map(w => [...w].reduce((sum, c) => sum + c.charCodeAt(0) - 64, 0));
  const zone = root(words.reduce((a, b) => a + b, 0));
  const vector = new Array(10).fill(0);
  for (const n of words) vector[root(n)] += 1;
  vector[zone] += 2;
  const total = vector.reduce((a, b) => a + b, 0);
  return { zone, vector: vector.map(v => Number((v / total).toFixed(8))) };
}
