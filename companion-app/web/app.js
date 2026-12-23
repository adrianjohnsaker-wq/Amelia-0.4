'use strict';
(function () {
  const BASE = 'https://rcgmtdponfljpribggsq.supabase.co';
  const KEY = 'sb_publishable_3v_kyheXh9ODr0qQl1cXdg_5kPbHQIm'; // public client key; row level security applies
  const $ = id => document.getElementById(id);
  const load = (k, d) => { try { const v = JSON.parse(localStorage.getItem(k)); return v === null ? d : v; } catch (e) { return d; } };
  const save = (k, v) => localStorage.setItem(k, JSON.stringify(v));

  let session = load('al.session', null);
  let dialogue = load('al.dialogue', []);
  let state = null, timer = null, busy = false;

  async function call(url, options) {
    const res = await fetch(url, options);
    const body = await res.json().catch(() => null);
    if (!res.ok) throw new Error((body && (body.error_description || body.msg || body.error || body.message)) || 'Request failed (' + res.status + ')');
    return body;
  }

  function keep(body) {
    if (!body || !body.access_token) throw new Error('No session was returned.');
    session = { access: body.access_token, refresh: body.refresh_token, expires: Date.now() + body.expires_in * 1000 };
    save('al.session', session);
  }
  const auth = (grant, payload) => call(BASE + '/auth/v1/token?grant_type=' + grant,
    { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });

  let refreshing = null;
  async function headers() {
    if (!session) throw new Error('Signed out.');
    if (session.expires < Date.now() + 60000) {
      refreshing = refreshing || auth('refresh_token', { refresh_token: session.refresh }).then(keep).finally(() => { refreshing = null; });
      await refreshing;
    }
    return { apikey: KEY, Authorization: 'Bearer ' + session.access };
  }

  // The only requests this app makes for her record. Both are GETs: nothing here writes to it.
  // Her record is several megabytes and costly to query, so read its timestamp first and the state only if it changed.
  let stamp = null;
  async function readHer() {
    const record = async select => {
      const rows = await call(BASE + '/rest/v1/amelia_research_records?store=eq.runtime&record_id=eq.live-checkpoint&select=' +
        select, { headers: await headers() });
      if (!rows.length) throw new Error('No live record is visible to this account.');
      return rows[0];
    };
    const latest = (await record('updated_at')).updated_at;
    if (state && latest === stamp) return state;
    state = AmeliaCore.parseState(await record(AmeliaCore.stateSelect()));
    stamp = latest;
    drawState();
    return state;
  }

  async function refresh() {
    try {
      await readHer();
      $('status').textContent = 'Step ' + state.step + ' · zone ' + state.zone + ' · saved ' + new Date(state.updatedAt).toLocaleTimeString();
    } catch (e) {
      $('status').textContent = 'Could not read her record: ' + e.message;
    }
  }

  function el(tag, text, cls) { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; if (cls) n.className = cls; return n; }

  function drawState() {
    const g = state.governor;
    $('metrics').replaceChildren(...[
      ['Step', state.step], ['Zone', state.zone], ['Governor', g.status], ['Tension', g.tension.toFixed(3)],
      ['Continuity', (g.continuity * 100).toFixed(1) + '%'], ['Anti-lock', g.antiLock.toFixed(1) + '%'],
      ['Scaffold stage', g.stage], ['Runtime', state.kind]
    ].map(([k, v]) => { const d = el('div'); d.append(el('small', k), el('b', String(v))); return d; }));
    $('transitions').replaceChildren(...state.events.map(e => el('li', '#' + e.step + '  zone ' + e.from + ' → ' + e.to +
      (e.encounters.length ? '  · ' + e.encounters.map(x => x.channel + ' ' + x.disposition.toLowerCase()).join(', ') : ''))));
    drawNumogram();
  }

  const POS = [[180, 405], [265, 125], [300, 215], [95, 45], [255, 320], [105, 320], [180, 45], [60, 215], [95, 125], [180, 240]];
  function svg(tag, attrs, text) {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function drawNumogram() {
    const nodes = [];
    const line = (a, b, cls) => svg('line', { x1: POS[a][0], y1: POS[a][1], x2: POS[b][0], y2: POS[b][1], class: cls });
    for (let i = 0; i < 5; i++) nodes.push(line(i, 9 - i, 'syzygy'));
    state.events.slice().reverse().forEach(e => { if (e.from !== e.to && POS[e.from] && POS[e.to]) nodes.push(line(e.from, e.to, 'path')); });
    for (let id = 0; id < 10; id++) {
      const z = state.zones.find(x => x.id === id);
      const [x, y] = POS[id];
      nodes.push(svg('circle', { cx: x, cy: y, r: 16 + 14 * (z ? z.activation : 0), class: id === state.zone ? 'zone here' : 'zone' }));
      nodes.push(svg('text', { x, y: y + 6 }, String(id)));
    }
    $('numogram').replaceChildren(...nodes);
  }

  const relay = () => {
    const r = load('al.relay', { url: '', token: '' });
    let url = r.url || window.AMELIA_RELAY_URL || '';
    try { const u = new URL(url); if (u.pathname === '/') url = u.origin + '/api/amelia-language'; } catch (e) { /* not an address yet */ }
    return { url, token: r.token };
  };
  function drawLog() {
    $('log').replaceChildren(...dialogue.map(m => {
      const d = el('div', undefined, 'msg ' + m.role);
      d.append(el('p', m.text));
      if (m.meta) d.append(el('small', m.meta));
      return d;
    }));
    $('log').scrollTop = $('log').scrollHeight;
  }
  function add(role, text, meta) {
    dialogue.push({ role, text, meta, at: new Date().toISOString() });
    dialogue = dialogue.slice(-500);
    try { save('al.dialogue', dialogue); } catch (e) { $('status').textContent = 'Tablet storage is full: export the conversation.'; }
    drawLog();
  }

  async function remember(text) {
    const r = await call(BASE + '/functions/v1/amelia-remember',
      { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, await headers()), body: JSON.stringify({ text }) });
    return 'sent to her Outside stream (zone ' + r.zone + ')';
  }

  async function send(event) {
    event.preventDefault();
    const text = $('message').value.trim();
    if (!text || busy) return;
    const cfg = relay();
    if (!cfg.url || !cfg.token) { $('status').textContent = 'Enter your relay address and token in Settings first.'; return; }
    busy = true; $('send').disabled = true;
    const before = dialogue.filter(m => m.role === 'user' || m.role === 'amelia').slice(-8).map(m => ({ role: m.role, text: m.text }));
    $('message').value = '';
    save('al.draft', '');
    add('user', text);
    try {
      if (load('al.memory', false) === true) {
        try { add('note', 'Memory: ' + await remember(text)); }
        catch (e) { add('note', 'Memory: not sent (' + e.message + ')'); }
      }
      const s = await readHer();
      const reply = await call(cfg.url, { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + cfg.token },
        body: JSON.stringify({ message: text, substrateReadout: AmeliaCore.readout(s), recentDialogue: before }) });
      if (!reply || typeof reply.text !== 'string' || !reply.text.trim()) throw new Error('The relay returned no text.');
      add('amelia', AmeliaCore.plain(reply.text), 'step ' + s.step + ' · zone ' + s.zone + (reply.model ? ' · ' + reply.model : ''));
    } catch (e) {
      add('note', 'No reply: ' + e.message);
    } finally {
      busy = false; $('send').disabled = false;
    }
  }

  function banner() {
    const on = load('al.memory', false) === true;
    $('memory').checked = on;
    $('memory-banner').textContent = on ? 'Memory ON: what you send enters her history.' : 'Memory off: talking does not change her.';
    $('memory-banner').className = on ? 'on' : '';
  }

  function exportData() {
    const content = JSON.stringify({ kind: 'AMELIA_LIVE_EXPORT_V1', exportedAt: new Date().toISOString(), state, dialogue }, null, 2);
    const name = 'amelia-live-' + new Date().toISOString().replace(/[:.]/g, '-') + '.json';
    if (window.AmeliaAndroid) { window.AmeliaAndroid.save(name, content); return; }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([content], { type: 'application/json' }));
    a.download = name; a.click();
  }

  function show(signedIn) {
    $('signin').hidden = signedIn; $('app').hidden = !signedIn;
    clearInterval(timer);
    if (!signedIn) { $('status').textContent = 'Not signed in'; return; }
    $('status').textContent = 'Reading her record…';
    drawLog(); banner(); refresh();
    timer = setInterval(() => { if (!document.hidden) refresh(); }, 60000);
  }

  $('signin-form').addEventListener('submit', async e => {
    e.preventDefault();
    try { keep(await auth('password', { email: $('email').value.trim(), password: $('password').value })); $('password').value = ''; show(true); }
    catch (err) { $('status').textContent = 'Sign-in failed: ' + err.message; }
  });
  function openTab(name) {
    document.querySelectorAll('nav button').forEach(x => x.classList.toggle('on', x.dataset.tab === name));
    document.querySelectorAll('.tab').forEach(t => { t.hidden = t.id !== name; });
    save('al.tab', name);
  }
  document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => openTab(b.dataset.tab)));
  $('chat-form').addEventListener('submit', send);
  $('refresh').addEventListener('click', refresh);
  $('export').addEventListener('click', exportData);
  // Android may restart the app while you are off copying something, so keep what is typed as it is typed.
  const keepRelay = () => save('al.relay', { url: $('relay-url').value.trim(), token: $('relay-token').value.trim() });
  $('relay-url').addEventListener('input', keepRelay);
  $('relay-token').addEventListener('input', keepRelay);
  $('message').addEventListener('input', () => save('al.draft', $('message').value));
  $('save-relay').addEventListener('click', () => {
    const url = $('relay-url').value.trim();
    if (url && !url.startsWith('https://')) { $('status').textContent = 'The relay address must start with https://'; return; }
    save('al.relay', { url, token: $('relay-token').value.trim() });
    $('status').textContent = 'Relay saved on this tablet.';
  });
  $('memory').addEventListener('change', () => {
    const want = $('memory').checked;
    save('al.memory', want && window.confirm('Turn memory on? What you send will permanently enter her history.'));
    banner();
  });
  $('signout').addEventListener('click', () => { session = null; state = null; localStorage.removeItem('al.session'); save('al.memory', false); show(false); });

  $('relay-url').value = relay().url; $('relay-token').value = relay().token;
  $('message').value = load('al.draft', '');
  openTab(['talk', 'state', 'settings'].includes(load('al.tab', 'talk')) ? load('al.tab', 'talk') : 'talk');
  show(!!session);
})();
