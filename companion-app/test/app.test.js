'use strict';
// node test/app.test.js [screenshot-dir] : the app in Chromium against a stubbed Supabase and relay. Nothing real is called.
const fs = require('fs'), path = require('path'), assert = require('assert');
const { chromium } = require('playwright');
const web = path.join(__dirname, '..', 'web'), shots = process.argv[2];

const zones = Object.fromEntries(Array.from({ length: 10 }, (_, id) => [id, { id, name: 'Zone-' + id, activation: (id * 37 % 10) / 10 }]));
const row = { updated_at: '2026-12-23T03:35:07+00:00', revision: '3710', updatedAt: '2026-12-23T03:35:07Z', runner: { lastTickAt: '2026-12-23T03:35:07Z' }, kind: 'nd1', zone: 9, step: 61345,
  objective: 'Bounded Zone-9 Phase Coherence & Canalization',
  snapshot: { governor: { governorStatus: 'NOMINAL', deformationFieldTension: 0.6162, identityContinuityScore: 0.9803, antiLockIntegrity: 100, scaffoldSheddingStage: 3 }, zones, activeSyzygies: [] } };
[[9, 9], [1, 9], [8, 1], [7, 8]].forEach(([from, to], i) => { row['e' + (i + 1)] = { depth: 61345 - i, fromZone: from, targetZone: to, encounters: [{ channel: 'SYNTHETIC_FIELD', disposition: 'ATTEND' }] }; });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 800, height: 1180 }, deviceScaleFactor: shots ? 2 : 1 });
  const seen = [], errors = [];
  let relayBody = null, fullReads = 0;
  page.on('pageerror', e => errors.push(e.message));
  page.on('dialog', d => d.accept());
  await page.route('**/*', async route => {
    const req = route.request(), url = new URL(req.url());
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
    const send = body => route.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify(body) });
    if (url.hostname === 'appassets.androidplatform.net') {
      const file = url.pathname.slice(1);
      const type = file.endsWith('.js') ? 'text/javascript' : file.endsWith('.css') ? 'text/css' : 'text/html';
      return route.fulfill({ status: 200, contentType: type, body: fs.readFileSync(path.join(web, file)) });
    }
    seen.push(req.method() + ' ' + url.pathname);
    if (url.pathname === '/auth/v1/token') return send({ access_token: 'a', refresh_token: 'r', expires_in: 3600 });
    if (url.pathname === '/rest/v1/amelia_research_records') { if (url.searchParams.get('select') !== 'updated_at') fullReads++; return send([row]); }
    if (url.pathname === '/functions/v1/amelia-remember') return send({ zone: 4 });
    if (url.pathname === '/api/amelia-language') { relayBody = req.postDataJSON(); return send({ text: '## Zone\n**Now** <b>not markup</b> I am at zone 9.', model: 'stub' }); }
    return route.fulfill({ status: 404, body: '' });
  });

  await page.goto('https://appassets.androidplatform.net/index.html');
  await page.fill('#email', 'someone@example.com'); await page.fill('#password', 'password1'); await page.click('#signin-form button');
  await page.waitForFunction(() => document.getElementById('status').textContent.includes('61345'));
  await page.click('[data-tab=settings]');
  assert.strictEqual(await page.isChecked('#memory'), false, 'memory starts off');
  await page.fill('#relay-url', 'https://relay.example/api/amelia-language'); await page.fill('#relay-token', 't'); await page.click('#save-relay');
  await page.click('[data-tab=talk]');
  const say = async (text, replies) => { await page.fill('#message', text); await page.click('#send'); await page.waitForFunction(n => document.querySelectorAll('.msg.amelia').length === n, replies); };
  await say('Where are you now?', 1);
  assert.strictEqual(fullReads, 1, 'unchanged record is not fetched again');
  assert(!seen.some(s => s.includes('amelia-remember')), 'memory off sends nothing to her stream');
  assert(relayBody.substrateReadout.includes('Step 61345') && relayBody.substrateReadout.includes('5::4 Katak'));
  assert(!(await page.textContent('.msg.amelia p')).includes('**'));
  assert.strictEqual(await page.locator('.msg.amelia b').count(), 0, 'reply is shown as text');
  if (shots) await page.screenshot({ path: path.join(shots, 'talk.png') });
  await page.click('[data-tab=state]');
  assert.strictEqual(await page.locator('#numogram circle').count(), 10);
  if (shots) await page.screenshot({ path: path.join(shots, 'state.png') });
  await page.click('[data-tab=settings]'); await page.check('#memory'); await page.click('[data-tab=talk]');
  await say('Remember this.', 2);
  assert.strictEqual(seen.filter(s => s === 'POST /functions/v1/amelia-remember').length, 1);
  await page.click('[data-tab=settings]');
  const [download] = await Promise.all([page.waitForEvent('download'), page.click('#export')]);
  assert(JSON.parse(fs.readFileSync(await download.path())).dialogue.length >= 4);
  assert(seen.filter(s => s.includes('amelia_research_records')).every(s => s.startsWith('GET ')), 'her record is only read');
  await page.reload(); await page.waitForSelector('.msg.amelia', { state: 'attached' });
  // What is typed, and the tab, survive the app being restarted.
  await page.click('[data-tab=settings]'); await page.fill('#relay-token', 'typed-not-saved'); await page.reload();
  assert(await page.isVisible('#relay-token'), 'reopens on the same tab');
  assert.strictEqual(await page.inputValue('#relay-token'), 'typed-not-saved');
  assert.deepStrictEqual(errors, []);
  await browser.close();
  console.log('all app checks passed');
})().catch(e => { console.error(e); process.exit(1); });
