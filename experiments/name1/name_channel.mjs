// NAME-1 name channel (experiments/NAME1_DRAFT_01DEC.md). Her linguistic reduction (src/outside/LinguisticReduction.ts,
// cipher A1Z26) sums each word's letter values, reduces each sum to a zone (0 stays 0; otherwise ((n-1) mod 9) + 1),
// and appends the zone of the total. For a one-word name the route is [z, z], so the reduction alone carries one zone.
// The channel therefore carries the letters in order: each letter's zone. (Decision 1, recommended default.)
// Controls: the same-zone name (a seeded draw among the other names with the same reduction zone) and the shuffled letters
// (the same letters in a seeded order: the same sum, the same reduction zone, the order changed).

export const letterValue = c => c.charCodeAt(0) - 64; // A = 1 ... Z = 26
export const digitalZone = n => (n === 0 ? 0 : ((n - 1) % 9) + 1);

function fold(name) {
  return name.normalize('NFKD').replace(/[̀-ͯ]/g, '').toUpperCase();
}
export function letters(name) {
  return [...fold(name)].filter(c => c >= 'A' && c <= 'Z').join('');
}
export function letterZones(name) {
  return [...letters(name)].map(c => digitalZone(letterValue(c)));
}
export function reductionZone(name) {
  return digitalZone([...letters(name)].reduce((s, c) => s + letterValue(c), 0));
}
export function routeZones(name) {
  const words = fold(name).replace(/[^A-Z]+/g, ' ').trim().split(/\s+/);
  const wordZones = words.map(w => digitalZone([...w].reduce((s, c) => s + letterValue(c), 0)));
  return [...wordZones, reductionZone(name)];
}
export function shuffledLetterZones(name, rnd) {
  const cs = [...letters(name)];
  for (let i = cs.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [cs[i], cs[j]] = [cs[j], cs[i]];
  }
  return cs.map(c => digitalZone(letterValue(c)));
}
export function sameZoneControl(name, names, rnd) {
  const z = reductionZone(name);
  const others = names.filter(n => n !== name && reductionZone(n) === z);
  if (others.length === 0) return null;
  return others[Math.floor(rnd() * others.length)];
}
