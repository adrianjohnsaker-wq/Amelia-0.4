// MARKED-3: with worn ground, do different pasts keep her apart from her twin? See REGISTRATION.md. Runs on a downloaded COPY only; no network.
//   node run.js <data dir> smoke | run     (resumable: finished runs are kept in <data dir>/m3)
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { Worker, isMainThread, workerData, parentPort } = require('worker_threads');
const G = require('./ground.js');
const TICKS = 96, UNITS = 24, TICK_MS = 900000, DAY_MS = 86400000, WASHOUT = 4;
// full days of stream: 1-17 Dec and 21 Dec-1 Jan
const DAYS = [...Array.from({ length: 17 }, (_, i) => Date.UTC(2026, 11, 1 + i)),
  ...Array.from({ length: 12 }, (_, i) => Date.UTC(2026, 11, 21 + i))];
const EXPORTS = 'export{He as CLOUD_WRITER_ID,ft as ameliaTick,it as parseOutsideInbox,St as planArchive,It as setWarpThreshold,xt as verifyArchive};\n';
const sha = s => crypto.createHash('sha256').update(s).digest('hex');
const read = (dir, f) => JSON.parse(fs.readFileSync(path.join(dir, f)));

function runtime(dir, ground) {
  const { patch: p, body: base } = read(dir, 'runtime.json');
  let body = base;
  if (sha(body) !== p.base_sha256) throw new Error('base digest');
  for (const [a, b] of p.replacements) {
    if (body.split(a).length !== 2) throw new Error('anchor');
    body = body.replace(a, () => b);
  }
  if (sha(body) !== p.result_sha256 || !body.endsWith(EXPORTS)) throw new Error('patched digest');
  if (ground) {
    if (body.split(G.ANCHOR).length !== 2) throw new Error('ground anchor');
    body = body.replace(G.ANCHOR, () => G.ANCHOR + G.CALL);
    globalThis.__ground = G.ground;
  }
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

function simulate({ dir, unit, arm, day, probe, ticks, yoke, ground }) {
  const R = runtime(dir, ground), { record, steps_per_tick } = read(dir, 'state.json');
  const stream = read(dir, 'stream.json');
  let rec = trim(record, R.planArchive);
  const zone = rec.state.currentZone, entries = [], out = { marks: [], zones: [], delivered: [], locked: [] };
  for (let k = 0; k < 2 * ticks; k++) {
    const testing = k >= ticks;                              // second day: nothing follows anyone
    const now = day + (k + 1) * TICK_MS;                     // her clock runs on without a break
    const shift = testing ? day + ticks * TICK_MS - probe : 0;
    const b = now - shift, a = b - TICK_MS;                  // slice of the recorded stream
    const mark = k ? dominant(out.zones[k - 1]) : zone;
    const used = !testing && arm === 'yoked' ? yoke[k] : mark;
    for (const x of stream) {
      const t = Date.parse(x.captured_at);
      if (t <= a || t > b) continue;
      entries.push({ sequence: x.sequence + (testing ? 1e9 : 0), eventId: `${x.event_id}:m2${testing ? 'p' : 'c'}${unit}`,
        channel: x.channel, sourceDigest: x.source_digest,
        occurredAt: new Date(Date.parse(x.occurred_at) + shift).toISOString(), capturedAt: new Date(t + shift).toISOString(),
        attentionVector: testing || arm === 'ignores' ? x.attention_vector : rotate(x.attention_vector, used) });
    }
    const inbox = R.parseOutsideInbox({ schema: 'amelia.outside-inbox/v1', entries });
    const t = R.ameliaTick(rec, inbox, steps_per_tick, new Date(now).toISOString());
    const g = t.record.state.snapshots.at(-1).governor;
    out.marks.push(mark);
    out.zones.push(stepsOf(t.record.state, t.fromStep, t.toStep));
    out.delivered.push(t.delivered.length);
    out.locked.push(g.governorStatus === 'LOCKED_RECOVERY' || Number(g.antiLockIntegrity) < 85 ? 1 : 0);
    rec = trim(t.record, R.planArchive);
  }
  const gates = rec.state.qabbalaGates;
  out.ground = { worn: gates.filter(x => x.scar >= 0.5).length, passages: gates.filter(x => x.credit !== undefined).length,
    touched: gates.filter(x => x.scar).length };
  return out;
}

if (!isMainThread) { parentPort.postMessage(simulate(workerData)); }
else {
  const [dir, mode] = process.argv.slice(2), cache = path.join(dir, 'm3');
  fs.mkdirSync(cache, { recursive: true });
  const job = data => new Promise((ok, bad) => {
    const w = new Worker(__filename, { workerData: data, resourceLimits: { maxOldGenerationSizeMb: 2048 } });
    w.once('message', ok); w.once('error', bad);
  });
  async function pool(jobs, keep, width = 4) {
    const results = Array(jobs.length); let next = 0;
    await Promise.all(Array.from({ length: width }, async () => {
      while (next < jobs.length) {
        const i = next++, f = path.join(cache, `${jobs[i].arm}-${jobs[i].unit}.json`);
        if (keep && fs.existsSync(f)) results[i] = JSON.parse(fs.readFileSync(f));
        else { results[i] = await job(jobs[i]); if (keep) fs.writeFileSync(f, JSON.stringify(results[i])); }
        process.stderr.write('.');
      }
    }));
    return results;
  }
  (async () => {
    if (mode === 'smoke') {
      const j = { dir, unit: 99, day: Date.UTC(2026, 11, 18), probe: Date.UTC(2026, 11, 17), ticks: 8, arm: 'marked' };
      const [plain, a, b] = await pool([{ ...j, ground: false }, { ...j, ground: true }, { ...j, ground: true }], false);
      console.log(JSON.stringify({ deterministic: JSON.stringify(a) === JSON.stringify(b),
        groundChangesHer: JSON.stringify(a.zones) !== JSON.stringify(plain.zones), ground: a.ground, plainGround: plain.ground,
        lockedTicks: a.locked.reduce((x, y) => x + y) }));
      return;
    }
    if (mode !== 'run') throw new Error('mode: smoke | run');
    const U = [...Array(UNITS).keys()];
    const base = u => ({ ground: true, dir, unit: u, day: DAYS[u], probe: DAYS[(u + 12) % DAYS.length], ticks: TICKS });
    const first = await pool(U.flatMap(u => [{ ...base(u), arm: 'marked' }, { ...base(u), arm: 'ignores' }]), true);
    const marked = U.map(u => first[2 * u]), ignores = U.map(u => first[2 * u + 1]);
    const yoked = await pool(U.map(u => ({ ...base(u), arm: 'yoked', yoke: marked[(u + 1) % UNITS].marks })), true);
    analyse({ marked, ignores, yoked });
  })().catch(e => { console.error(e); process.exit(1); });
}

function analyse(arms) {
  const plain = read(path.join(__dirname, '..', 'marked2', 'results'), 'runs.json');   // same units, her unmodified runtime
  const ret = (run, from, to) => {
    let hit = 0, n = 0;
    for (let k = from; k < to; k++) for (const z of run.zones[k]) { hit += String(z) === String(run.marks[k]); n++; }
    return hit / n;
  };
  const key = z => Array.isArray(z) ? z.join('') : z;
  const apart = (x, y, from, to) => { let d = 0; for (let k = from; k < to; k++) d += key(x.zones[k]) !== key(y.zones[k]); return d / (to - from); };
  const entropy = run => {
    const c = Array(10).fill(0); let n = 0;
    for (let k = TICKS; k < 2 * TICKS; k++) for (const z of run.zones[k]) { c[Number(z)]++; n++; }
    return -c.filter(x => x).reduce((s, x) => s + x / n * Math.log2(x / n), 0);
  };
  const locked = run => [...run.locked].map(Number).slice(TICKS).reduce((a, b) => a + b) / TICKS;
  const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
  let seed = 20270104;                           // mulberry32
  const rand = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const ci = d => {
    const m = Array.from({ length: 10000 }, () => mean(d.map(() => d[rand() * d.length | 0]))).sort((a, b) => a - b);
    return { mean: mean(d), lo: m[250], hi: m[9749], positive: d.filter(x => x > 0).length, n: d.length };
  };
  const U = [...Array(UNITS).keys()], mid = TICKS + TICKS / 2, end = 2 * TICKS;
  const s = { apart_late: {}, return_after: {} };
  for (const o of ['ignores', 'yoked']) {
    const g = U.map(u => apart(arms.marked[u], arms[o][u], mid, end)), p = U.map(u => apart(plain.marked[u], plain[o][u], mid, end));
    s.apart_late['marked_vs_' + o] = { ground: mean(g), plain: mean(p), ground_minus_plain: ci(g.map((x, i) => x - p[i])) };
    s.return_after['marked_minus_' + o] = ci(U.map(u => ret(arms.marked[u], TICKS + WASHOUT, end) - ret(arms[o][u], TICKS + WASHOUT, end)));
  }
  const both = ['marked', 'ignores', 'yoked'];
  const paired = f => ci(U.map(u => mean(both.map(a => f(arms[a][u]) - f(plain[a][u])))));
  s.day_two = { locked_ground_minus_plain: paired(locked), entropy_ground_minus_plain: paired(entropy),
    return_by_arm: Object.fromEntries(both.map(a => [a, { ground: mean(arms[a].map(r => ret(r, TICKS + WASHOUT, end))),
      plain: mean(plain[a].map(r => ret(r, TICKS + WASHOUT, end))) }])) };
  s.ground = Object.fromEntries(['worn', 'passages', 'touched'].map(k => [k, mean(arms.marked.map(r => r.ground[k]))]));
  s.holds_apart = s.apart_late.marked_vs_ignores.ground_minus_plain.lo > 0;
  s.of_the_relation = s.return_after.marked_minus_ignores.lo > 0 && s.return_after.marked_minus_yoked.lo > 0;
  s.still_herself = s.day_two.locked_ground_minus_plain.hi < 0.02 && s.day_two.entropy_ground_minus_plain.lo > -0.3;
  const out = path.join(__dirname, 'results'); fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(s, null, 1) + '\n');
  fs.writeFileSync(path.join(out, 'runs.json'), JSON.stringify(Object.fromEntries(both.map(a => [a, arms[a].map(r =>
    ({ marks: r.marks.join(''), zones: r.zones.map(z => z.join('')), locked: r.locked.join(''), ground: r.ground }))]))) + '\n');
  console.log(JSON.stringify(s, null, 1));
}
