// amelia-remember: used only when the person turns "She remembers what I say" on in Amelia Live.
// It adds one LINGUISTIC encounter to her Outside stream. Her words are not stored: only zone weights and a
// digest salted with a random value. It never touches her checkpoint; her runner and Governor decide what happens.
// Only the account that owns her live record may call it.
import { reduce } from './encounter.js';

const URL_ = Deno.env.get('SUPABASE_URL')!, KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const H = { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' };
const CORS = {
  'Access-Control-Allow-Origin': 'https://appassets.androidplatform.net',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...CORS } });
const rest = (path: string, init: RequestInit = {}) => fetch(`${URL_}/rest/v1/${path}`, { ...init, headers: { ...H, ...(init.headers ?? {}) } });
const hex = async (s: string) => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))), x => x.toString(16).padStart(2, '0')).join('');

async function isOwner(authorization: string) {
  const who = await fetch(`${URL_}/auth/v1/user`, { headers: { apikey: KEY, Authorization: authorization } });
  if (!who.ok) return false;
  const { id } = await who.json();
  if (!id) return false;
  const rows = await (await rest(`amelia_research_records?store=eq.runtime&record_id=eq.live-checkpoint&user_id=eq.${encodeURIComponent(id)}&select=user_id`)).json();
  return Array.isArray(rows) && rows.length === 1;
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
  if (req.method !== 'POST') return json({ error: 'method not allowed' }, 405);
  try {
    if (!await isOwner(req.headers.get('Authorization') ?? '')) return json({ error: 'not allowed' }, 403);
    const { text } = await req.json().catch(() => ({}));
    if (typeof text !== 'string' || !text.trim() || text.length > 4000) return json({ error: 'a message of 1 to 4000 characters is needed' }, 400);
    const r = reduce(text);
    if (!r) return json({ error: 'the message has no letters to reduce' }, 400);
    const id = crypto.randomUUID(), at = new Date().toISOString(), eventId = 'linguistic:chat-' + id;
    const sourceDigest = await hex(crypto.randomUUID() + '\0' + text);
    // The stream's sequence is shared with the ingress cycle: take the next free one, and try again if it was taken.
    for (let attempt = 0; attempt < 4; attempt++) {
      const [last] = await (await rest('amelia_outside_stream?select=sequence&order=sequence.desc&limit=1')).json();
      const [st] = await (await rest('amelia_outside_state?id=eq.ingress&select=sequence')).json();
      const sequence = Math.max(Number(last?.sequence) || 0, Number(st?.sequence) || 0) + 1;
      const put = await rest('amelia_outside_stream', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify([{
        sequence, event_id: eventId, channel: 'LINGUISTIC', source_digest: sourceDigest, attention_vector: r.vector,
        occurred_at: at, captured_at: at, cycle: 'amelia-live-app',
        event: { schemaVersion: 1, eventId, sequence, channel: 'LINGUISTIC', kind: 'CHAT_TRACE', occurredAt: at, capturedAt: at, origin: 'amelia-live-app' } }]) });
      if (put.status === 409) continue;
      if (!put.ok) throw new Error('stream write ' + put.status);
      await rest(`amelia_outside_state?id=eq.ingress&sequence=lt.${sequence}`, { method: 'PATCH', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ sequence }) });
      return json({ eventId, zone: r.zone });
    }
    return json({ error: 'the stream is busy, try again' }, 503);
  } catch (e) {
    console.error(e);
    return json({ error: 'could not record the encounter' }, 500);
  }
});
