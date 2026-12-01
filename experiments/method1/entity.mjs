// METHOD-1 serial-to-entity lookup (experiments/METHOD1_DRAFT_01DEC.md, "The cast"). A terminal's absolute value is a Mesh
// serial (0 to 44). The Pandemonium Matrix gives the entity: name, key, zones (the span a-b), netSpan, mesh, pitch and
// classification. The matrix is a copy of experiments/pf1/pandemonium-45.json (CCRU extracts), pinned by sha256: the load
// fails if the file differs.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

export const MATRIX_SHA256 = '741cf541e6eda6973118ecb86018f6d1e69978a01603ac985ff6b4d091b08521';

const raw = readFileSync(new URL('../pf1/pandemonium-45.json', import.meta.url));
if (createHash('sha256').update(raw).digest('hex') !== MATRIX_SHA256) {
  throw new Error('pandemonium-45.json does not match the pinned checksum');
}
const matrix = JSON.parse(raw.toString('utf8'));
const bySerial = new Map(matrix.entries.map(e => [e.serial, e]));
if (bySerial.size !== 45) throw new Error('the matrix must hold 45 serials');

export function entityOfSerial(serial) {
  if (!Number.isInteger(serial) || serial < 0 || serial > 44) throw new Error('serial must be an integer from 0 to 44');
  const e = bySerial.get(serial);
  return { serial, key: e.key, zones: e.zones, span: e.netSpan, mesh: e.mesh, name: e.name, pitch: e.pitch, classification: e.classification };
}

export function allNames() {
  return matrix.entries.map(e => e.name);
}
