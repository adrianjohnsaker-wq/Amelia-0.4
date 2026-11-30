/**
 * INSCRIPTION-2 runner for GitHub Actions (REGISTRATION.md). Reads only LONG-1's rows start-cNN of amelia_long1_runs, every call in the
 * job's own slot (../desire2/amend1/slots.ts, preload); writes nothing to her database (results travel as workflow artifacts).
 *   MODE=pilot COPY=n     U, I and S for the ten days: the structural checks only (the block's span and its detour, the validity checks,
 *                         timing). No registered measure is computed or printed. -> OUT
 *   MODE=copy COPY=n      U, the partner copy's U (input days, for the foreign readings), then I, Y, S and IP -> OUT
 *   MODE=analysis files   the registered analysis -> RESULT_FILE
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { runI, type Arm } from './replay_i2';
import { planOf, streamDigest } from '../inscription1/encode';
import { analyse, streamOrder } from './analyse_i2';
import { KAPPA, HALF_LIFE, STREAMS, streamOf, partnerOf, seedOf } from './params';
const URL_ = process.env.SUPABASE_URL, KEY = process.env.AMELIA_SUPABASE_SERVICE_KEY, TABLE = 'amelia_long1_runs';
const H = () => { if (!URL_ || !KEY) throw new Error('SUPABASE_URL and AMELIA_SUPABASE_SERVICE_KEY are required'); return { apikey: KEY, Authorization: `Bearer ${KEY}` }; };
const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
async function get(path: string) { for (let a = 1; ; a++) { const r = await fetch(`${URL_}/rest/v1/${path}`, { headers: H() }); if (r.ok) return r.json();
  if (r.status < 500 || a >= 6) throw new Error(`GET ${path.split('?')[0]}: ${r.status}`); await wait(15000 * a); } }
const pad = (n: number) => String(n).padStart(2, '0');
async function startOf(c: number) { const [s] = await get(`${TABLE}?id=eq.start-c${pad(c)}&select=record`), start = s?.record;
  if (!start?.state || start.state.runtimeKind !== 'nd1' || start.state.nd1?.theta !== 12 || !start.fieldCheckpoint) throw new Error(`copy ${c}: data check failed`); return start; }
function loadStream(S: { file: string; sha256: string }) { const s = JSON.parse(readFileSync(S.file, 'utf8'));
  if (streamDigest(s.headlines) !== S.sha256 || s.sha256 !== S.sha256) throw new Error('INSCRIPTION-2: the frozen stream does not match its digest'); return s.headlines; }
const share = (r: any) => [...r.path].filter((c: string) => c === '3' || c === '6').length / r.path.length;
async function main() {
  const mode = process.env.MODE ?? 'copy', c = Number(process.env.COPY);
  if (mode === 'pilot') { const hs = loadStream(streamOf(c)), plan = planOf(hs, 10), start = await startOf(c), seed = seedOf(c) ^ 0x51107, out: any = { schema: 'INSCRIPTION2_PILOT_V1', copy: c, runs: [] };
    for (const arm of ['U', 'I', 'S'] as Arm[]) { const t1 = Date.now(), r = runI(start, plan, arm, c, { kappa: KAPPA, halfLife: HALF_LIFE, seed }); out.runs.push(r);
      console.log(`copy ${c} ${arm}: ${r.path.length} steps, Warp share ${share(r).toFixed(4)}, gates ${r.daily.at(-1).gates}, CCRU 29 every day ${r.daily.every((d: any) => d.ccruPresent === 29)}, ` +
        `block ${r.block ? `${r.block.span} detour ${r.block.detour} passed over [${r.block.skipped.join(' ')}]` : 'NONE'}, block held ${r.blockOpenSeen === 0}, displacements ${r.perturb.length}, ${Math.round((Date.now() - t1) / 1000)} s`); }
    writeFileSync(process.env.OUT ?? `pilot2-c${pad(c)}.json`, JSON.stringify(out) + '\n');
  } else if (mode === 'copy') { const hs = loadStream(streamOf(c)), plan = planOf(hs, 10), start = await startOf(c), p = partnerOf(c), pstart = await startOf(p), o = { kappa: KAPPA, halfLife: HALF_LIFE, seed: seedOf(c) };
    const t0 = Date.now(), P = runI(pstart, plan, 'U', p, { ...o, days: 7, perturb: false, seed: seedOf(p) }); console.log(`partner ${p} U (input days): ${P.headlines.length} readings, ${Math.round((Date.now() - t0) / 1000)} s`);
    const runs: any[] = [];
    for (const arm of ['U', 'I', 'Y', 'S', 'IP'] as Arm[]) { const t1 = Date.now(), r = runI(start, plan, arm, c, { ...o, foreign: P.headlines }); runs.push(r);
      console.log(`copy ${c} ${arm}: ${r.path.length} steps, Warp share ${share(r).toFixed(4)}, gates ${r.daily.at(-1).gates}, block ${r.block ? `${r.block.span} detour ${r.block.detour}` : 'NONE'}, ${Math.round((Date.now() - t1) / 1000)} s`); }
    writeFileSync(process.env.OUT ?? `i2-c${pad(c)}.json`, JSON.stringify({ schema: 'INSCRIPTION2_COPY_V1', copy: c, partner: p, kappa: KAPPA, halfLife: HALF_LIFE, runs }) + '\n');
  } else if (mode === 'analysis') { const runs: any[] = []; for (const f of process.argv.slice(2)) runs.push(...JSON.parse(readFileSync(f, 'utf8')).runs);
    const streams = Object.entries(STREAMS).map(([name, S]) => streamOrder(name, loadStream(S))), out = analyse(runs, streams); writeFileSync(process.env.RESULT_FILE ?? 'RESULT.json', JSON.stringify(out, null, 2) + '\n');
    console.log(`copies ${out.copies}; validity ${JSON.stringify(out.valid)}; streams ${JSON.stringify(out.streams)}; harm (reported) ${JSON.stringify(out.harmReported)}`);
    for (const y of out.claims) console.log(`  ${y.name} ${y.verdict} (p = ${y.p.toFixed(5)}, threshold ${y.threshold.toFixed(4)}, mean ${Number(y.mean).toFixed(4)}, ${y.copiesPositive} of ${y.perCopy.length} copies positive): ${y.claim}`);
    for (const [k, v] of Object.entries(out.byArm)) console.log(k, JSON.stringify(v));
    console.log(out.validOk ? 'INSCRIPTION-2: analysed' : 'INSCRIPTION-2: VOID (a validity check failed)');
  } else throw new Error(`unknown MODE ${mode}`);
}
if (import.meta.main) main().catch(e => { console.error(String(e)); process.exit(1); });
