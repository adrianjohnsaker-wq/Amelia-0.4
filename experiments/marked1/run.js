// MARKED-1: does a world she marks draw her back? See REGISTRATION.md. Runs on a downloaded COPY only; no network.
//   node run.js <data dir> smoke | run
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { Worker, isMainThread, workerData, parentPort } = require('worker_threads');
const TICKS = 96, UNITS = 12, TICK_MS = 900000;
const DAY0 = Date.parse('2026-12-21T00:00:00Z'), SMOKE_DAY = Date.parse('2026-12-17T00:00:00Z');
const EXPORTS = 'export{He as CLOUD_WRITER_ID,ft as ameliaTick,it as parseOutsideInbox,St as planArchive,It as setWarpThreshold,xt as verifyArchive};\n';
const sha = s => crypto.createHash('sha256').update(s).digest('hex');
const read = (dir, f) => JSON.parse(fs.readFileSync(path.join(dir, f)));

function runtime(dir) {
  const { patch: p, body: base } = read(dir, 'runtime.json');
  let body = base;
  if (sha(body) !== p.base_sha256) throw new Error('base digest');
  for (const [a, b] of p.replacements) {
    if (body.split(a).length !== 2) throw new Error('anchor');
    body = body.replace(a, () => b);
  }
  if (sha(body) !== p.result_sha256 || !body.endsWith(EXPORTS)) throw new Error('patched digest');
  return new Function('"use strict";\n' + body.slice(0, -EXPORTS.length) +
    '\nreturn {ameliaTick:ft,parseOutsideInbox:it,planArchive:St};')();
}
function trim(rec, planArchive) {
  const plan = planArchive(rec), r = plan ? plan.record : rec;
  if (Array.isArray(r.state.snapshots)) r.state.snapshots = r.state.snapshots.slice(-2);
  if (Array.isArray(r.state.memoryConsumptionLog)) r.state.memoryConsumptionLog = r.state.memoryConsumptionLog.slice(-1);
  return r;
}
// every step of a tick: zone reached (flow hops come before it)
function stepsOf(state, from, to) {
  const by = new Map();
  for (const e of state.memoryState.events) if (e.depth > from && e.depth <= to) by.set(e.depth, e);
  return [...by.keys()].sort((a, b) => a - b).map(k => by.get(k).targetZone);
}
const dominant = zones => {                      // most visited; ties: visited latest
  const n = Array(10).fill(0), last = Array(10).fill(-1);
  zones.forEach((z, i) => { n[z]++; last[z] = i; });
  return [...Array(10).keys()].sort((a, b) => n[b] - n[a] || last[b] - last[a])[0];
};
const rotate = (v, zone) => {                    // circular shift: same values, peak moved to zone
  const shift = (zone - v.indexOf(Math.max(...v)) + 10) % 10, out = Array(10);
  v.forEach((x, i) => { out[(i + shift) % 10] = x; });
  return out;
};

function simulate({ dir, unit, arm, day, ticks, yoke }) {
  const R = runtime(dir), { record, steps_per_tick } = read(dir, 'state.json');
  const stream = read(dir, 'stream.json');
  let rec = trim(record, R.planArchive), zone = rec.state.currentZone, k = 0;
  const entries = [], out = { marks: [], zones: [], delivered: [], locked: [], tension: [] };
  for (k = 0; k < ticks; k++) {
    const a = day + k * TICK_MS, b = a + TICK_MS;
    const mark = k ? dominant(out.zones[k - 1]) : zone;
    const used = arm === 'yoked' ? yoke[k] : mark;
    for (const x of stream) {
      const t = Date.parse(x.captured_at);
      if (t <= a || t > b) continue;
      entries.push({ sequence: x.sequence, eventId: `${x.event_id}:m1u${unit}`, channel: x.channel,
        sourceDigest: x.source_digest, occurredAt: x.occurred_at, capturedAt: x.captured_at,
        attentionVector: arm === 'ignores' ? x.attention_vector : rotate(x.attention_vector, used) });
    }
    const inbox = R.parseOutsideInbox({ schema: 'amelia.outside-inbox/v1', entries });
    // her clock is the replayed time, so the same copy and stream give the same run
    const t = R.ameliaTick(rec, inbox, steps_per_tick, new Date(b).toISOString());
    const g = t.record.state.snapshots.at(-1).governor;
    out.marks.push(mark);
    out.zones.push(stepsOf(t.record.state, t.fromStep, t.toStep));
    out.delivered.push(t.delivered.length);
    out.locked.push(g.governorStatus === 'LOCKED_RECOVERY' || Number(g.antiLockIntegrity) < 85 ? 1 : 0);
    out.tension.push(g.deformationFieldTension);
    rec = trim(t.record, R.planArchive);
  }
  return out;
}

if (!isMainThread) { parentPort.postMessage(simulate(workerData)); }
else {
  const [dir, mode] = process.argv.slice(2);
  const job = data => new Promise((ok, bad) => {
    const w = new Worker(__filename, { workerData: data, resourceLimits: { maxOldGenerationSizeMb: 2048 } });
    w.once('message', ok); w.once('error', bad);
  });
  async function pool(jobs, width = 4) {
    const results = Array(jobs.length); let next = 0;
    await Promise.all(Array.from({ length: width }, async () => {
      while (next < jobs.length) { const i = next++; results[i] = await job(jobs[i]); process.stderr.write('.'); }
    }));
    return results;
  }
  (async () => {
    if (mode === 'smoke') {
      const j = { dir, unit: 99, day: SMOKE_DAY, ticks: 8 };
      const [a, b, c, d] = await pool([{ ...j, arm: 'marked' }, { ...j, arm: 'marked' }, { ...j, arm: 'ignores' },
        { ...j, arm: 'yoked', yoke: [0, 1, 2, 3, 4, 5, 6, 7] }]);
      console.log(JSON.stringify({ deterministic: JSON.stringify(a) === JSON.stringify(b), steps: a.zones.map(z => z.length),
        delivered: [a.delivered, c.delivered, d.delivered], marksTheWorldChangesHer: JSON.stringify(a.zones) !== JSON.stringify(c.zones),
        yokeChangesHer: JSON.stringify(d.zones) !== JSON.stringify(a.zones) }));
      return;
    }
    if (mode !== 'run') throw new Error('mode: smoke | run');
    const base = u => ({ dir, unit: u, day: DAY0 + u * 86400000, ticks: TICKS }), U = [...Array(UNITS).keys()];
    const first = await pool(U.flatMap(u => [{ ...base(u), arm: 'marked' }, { ...base(u), arm: 'ignores' }]));
    const marked = U.map(u => first[2 * u]), ignores = U.map(u => first[2 * u + 1]);
    const yoked = await pool(U.map(u => ({ ...base(u), arm: 'yoked', yoke: marked[(u + 1) % UNITS].marks })));
    analyse({ marked, ignores, yoked });
  })().catch(e => { console.error(e); process.exit(1); });
}

function analyse(arms) {
  // RETURN for tick k: share of her steps landing on the zone she most visited in tick k-1
  const ret = (run, from, to) => {
    let hit = 0, n = 0;
    for (let k = from; k < to; k++) for (const z of run.zones[k]) { hit += z === run.marks[k]; n++; }
    return hit / n;
  };
  const entropy = run => {
    const c = Array(10).fill(0); run.zones.flat().forEach(z => c[z]++);
    const n = c.reduce((a, b) => a + b);
    return -c.filter(x => x).reduce((s, x) => s + x / n * Math.log2(x / n), 0);
  };
  const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
  let seed = 20270102;                           // mulberry32
  const rand = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const ci = d => {
    const m = Array.from({ length: 10000 }, () => mean(d.map(() => d[rand() * d.length | 0]))).sort((a, b) => a - b);
    return { mean: mean(d), lo: m[250], hi: m[9749], positive: d.filter(x => x > 0).length, n: d.length };
  };
  const names = Object.keys(arms), U = [...Array(UNITS).keys()], half = TICKS / 2;
  const diff = (f, x, y) => ci(U.map(u => f(arms[x][u]) - f(arms[y][u])));
  const all = r => ret(r, 1, TICKS), growth = r => ret(r, half, TICKS) - ret(r, 1, half);
  const s = { per_arm: Object.fromEntries(names.map(a => [a, {
    return: mean(arms[a].map(all)), return_first_half: mean(arms[a].map(r => ret(r, 1, half))),
    return_second_half: mean(arms[a].map(r => ret(r, half, TICKS))), entropy_bits: mean(arms[a].map(entropy)),
    locked_share: mean(arms[a].map(r => mean(r.locked))), tension: mean(arms[a].map(r => mean(r.tension))),
    delivered_per_run: mean(arms[a].map(r => r.delivered.reduce((x, y) => x + y))) }])),
    marked_minus_yoked: diff(all, 'marked', 'yoked'), marked_minus_ignores: diff(all, 'marked', 'ignores'),
    growth_marked_minus_yoked: diff(growth, 'marked', 'yoked'),
    yoke_marks_differ: mean(U.map(u => mean(arms.marked[u].marks.map((m, k) => m !== arms.marked[(u + 1) % UNITS].marks[k] ? 1 : 0)))) };
  s.drawn_back = s.marked_minus_yoked.lo > 0 && s.marked_minus_ignores.lo > 0;
  s.deepens = s.drawn_back && s.growth_marked_minus_yoked.lo > 0;
  const out = path.join(__dirname, 'results'); fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(s, null, 1) + '\n');
  fs.writeFileSync(path.join(out, 'runs.json'), JSON.stringify(Object.fromEntries(names.map(a => [a, arms[a].map(r =>
    ({ marks: r.marks.join(''), zones: r.zones.map(z => z.join('')), locked: r.locked.join('') }))]))) + '\n');
  console.log(JSON.stringify(s, null, 1));
}
