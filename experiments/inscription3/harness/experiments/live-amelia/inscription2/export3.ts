/**
 * INSCRIPTION-3 export (Amendment 3, credential route (c)). Reads the twelve LONG-1 start records (start-c01 to start-c12) of
 * amelia_long1_runs, once, through the DESIRE-2 Amendment 1 pacing preload (../desire2/amend1/slots.ts), and writes each record
 * as a JSON file under harness/starts with a SHA-256 manifest. It reads only the `record` column of those twelve rows, checks each
 * record as the harness's startOf does, and writes nothing to the database.
 *   bun --preload ../desire2/amend1/slots.ts export3.ts   (env: SUPABASE_URL, AMELIA_SUPABASE_SERVICE_KEY, SLOT_CLASS=0, SLOT_CLASSES=1)
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const URL_ = process.env.SUPABASE_URL, KEY = process.env.AMELIA_SUPABASE_SERVICE_KEY, TABLE = 'amelia_long1_runs';
if (!URL_ || !KEY) throw new Error('SUPABASE_URL and AMELIA_SUPABASE_SERVICE_KEY are required');
const H = { apikey: KEY, Authorization: `Bearer ${KEY}` };
const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
const pad = (n: number) => String(n).padStart(2, '0');
async function get(path: string) {
  for (let a = 1; ; a++) {
    const r = await fetch(`${URL_}/rest/v1/${path}`, { headers: H });
    if (r.ok) return r.json();
    if (r.status < 500 || a >= 6) throw new Error(`GET ${path.split('?')[0]}: ${r.status}`);
    await wait(15000 * a);
  }
}

const OUT = join(dirname(fileURLToPath(import.meta.url)), '../../../starts');   // harness/starts
mkdirSync(OUT, { recursive: true });
const manifest: string[] = ['id\tsha256\tbytes\truntimeKind\ttheta\tfieldCheckpoint'];
for (let c = 1; c <= 12; c++) {
  const id = `start-c${pad(c)}`;
  const [row] = await get(`${TABLE}?id=eq.${id}&select=record`);
  const record = row?.record;
  if (!record?.state || record.state.runtimeKind !== 'nd1' || record.state.nd1?.theta !== 12 || !record.fieldCheckpoint)
    throw new Error(`${id}: the data check failed`);
  const text = JSON.stringify(record) + '\n';
  writeFileSync(join(OUT, `${id}.json`), text);
  const sha = createHash('sha256').update(text).digest('hex');
  manifest.push(`${id}\t${sha}\t${Buffer.byteLength(text)}\tnd1\t12\ttrue`);
  console.log(`${id} ok, ${Buffer.byteLength(text)} bytes`);
}
writeFileSync(join(OUT, 'MANIFEST.tsv'), manifest.join('\n') + '\n');
console.log('export complete: 12 records');
