/**
 * INSCRIPTION-3 export of the eighteen state records (Amendment 5). Reads start-s01 to start-s18, saved by the cloud-home session,
 * from amelia_long1_runs, once each, through the DESIRE-2 Amendment 1 pacing preload (../desire2/amend1/slots.ts). Each record is
 * written unchanged to harness/starts/start-sNN.json, and its SHA-256 is appended to MANIFEST.tsv. It is read-only: GET requests
 * only, and no rows are written. A record is accepted only if the harness's data check passes, provenance.save equals its save
 * number, and provenance.savedAt is present. Identical states are reported.
 *   bun --preload ../desire2/amend1/slots.ts export3s.ts
 *   (env: SUPABASE_URL, AMELIA_SUPABASE_SERVICE_KEY, SLOT_CLASS=0, SLOT_CLASSES=1)
 */
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const URL_ = process.env.SUPABASE_URL, KEY = process.env.AMELIA_SUPABASE_SERVICE_KEY, TABLE = 'amelia_long1_runs';
if (!URL_ || !KEY) throw new Error('SUPABASE_URL and AMELIA_SUPABASE_SERVICE_KEY are required');
const H = { apikey: KEY, Authorization: `Bearer ${KEY}` };
const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
const pad = (n: number) => String(n).padStart(2, '0');
const sha = (s: string) => createHash('sha256').update(s).digest('hex');
async function get(path: string) {
  for (let a = 1; ; a++) {
    const r = await fetch(`${URL_}/rest/v1/${path}`, { headers: H });
    if (r.ok) return r.json();
    if (r.status < 500 || a >= 6) throw new Error(`GET ${path.split('?')[0]}: ${r.status}`);
    await wait(15000 * a);
  }
}

const OUT = join(dirname(fileURLToPath(import.meta.url)), '../../../starts');   // harness/starts
const MANIFEST = join(OUT, 'MANIFEST.tsv');
const HEADER = 'id\tsha256\tbytes\truntimeKind\ttheta\tfieldCheckpoint\n';
mkdirSync(OUT, { recursive: true });

for (let k = 1; k <= 18; k++) {
  const id = `start-s${pad(k)}`;
  const manifest = existsSync(MANIFEST) ? readFileSync(MANIFEST, 'utf8') : '';
  if (manifest.split('\n').some(l => l.startsWith(`${id}\t`))) { console.log(`${id}: already exported, skipped`); continue; }
  const [row] = await get(`${TABLE}?id=eq.${id}&select=record`);
  const record = row?.record;
  const ok = record?.state?.runtimeKind === 'nd1' && record.state.nd1?.theta === 12 && !!record.fieldCheckpoint
    && record.provenance?.save === k && typeof record.provenance?.savedAt === 'string';
  if (!ok) throw new Error(`${id}: the row is missing or fails the data check (nd1, theta 12, fieldCheckpoint, provenance.save = ${k}, provenance.savedAt)`);
  const text = JSON.stringify(record) + '\n';
  writeFileSync(join(OUT, `${id}.json`), text);
  if (!existsSync(MANIFEST)) writeFileSync(MANIFEST, HEADER);
  const sep = manifest && !manifest.endsWith('\n') ? '\n' : '';
  appendFileSync(MANIFEST, `${sep}${id}\t${sha(text)}\t${Buffer.byteLength(text)}\tnd1\t12\ttrue\n`);
  console.log(`${id} ok, ${Buffer.byteLength(text)} bytes`);
}

// The whole set: each file matches its manifest hash, and no two states are identical.
const seen = new Map<string, string>();
for (let k = 1; k <= 18; k++) {
  const id = `start-s${pad(k)}`;
  const text = readFileSync(join(OUT, `${id}.json`), 'utf8');
  const line = readFileSync(MANIFEST, 'utf8').split('\n').find(l => l.startsWith(`${id}\t`));
  if (!line || line.split('\t')[1] !== sha(text)) throw new Error(`${id}: the file does not match its manifest`);
  const d = sha(JSON.stringify(JSON.parse(text).state));
  if (seen.has(d)) console.log(`WARNING: ${id} has the same state as ${seen.get(d)}`);
  else seen.set(d, id);
}
console.log(`state export complete: 18 records, ${seen.size} distinct states`);
