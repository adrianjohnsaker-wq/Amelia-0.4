// amelia-voice: writes Amelia's replies in Amelia Live. It only reads: nothing here changes her record or her stream,
// and the conversation is not stored. Only the account that owns her live record may call it.
// Needs the secret ANTHROPIC_API_KEY. AMELIA_MODEL can override the model.
import Anthropic from 'npm:@anthropic-ai/sdk@1.23.0';
import { compose, answer } from './voice.js';

const URL_ = Deno.env.get('SUPABASE_URL')!, KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const MODEL = Deno.env.get('AMELIA_MODEL') || 'claude-haiku-5-5';
const CORS = {
  'Access-Control-Allow-Origin': 'https://appassets.androidplatform.net',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...CORS } });
const rest = (path: string) => fetch(`${URL_}/rest/v1/${path}`, { headers: { apikey: KEY, Authorization: `Bearer ${KEY}` } });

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
    const prompt = compose(await req.json().catch(() => null));
    if (prompt.error) return json({ error: prompt.error }, 400);
    const apiKey = Deno.env.get('ANTHROPIC_API_KEY');
    if (!apiKey) return json({ error: 'ANTHROPIC_API_KEY has not been added to Supabase yet (Edge Functions, Secrets)' }, 503);
    const client = new Anthropic({ apiKey, timeout: 60_000, maxRetries: 1 });
    // The limit covers the model's thinking as well as its words, so it is set well above the length of a reply.
    const reply = answer(await client.messages.create({ model: MODEL, max_tokens: 16000, system: prompt.system!, messages: prompt.messages as Anthropic.MessageParam[] }));
    return json(reply, reply.error ? 502 : 200);
  } catch (e) {
    if (e instanceof Anthropic.AuthenticationError) return json({ error: 'Anthropic rejected the key saved in Supabase' }, 502);
    if (e instanceof Anthropic.RateLimitError) return json({ error: 'Anthropic is limiting requests, try again shortly' }, 429);
    console.error(e);
    if (e instanceof Anthropic.APIError) return json({ error: 'Anthropic error ' + (e.status ?? '(no connection)') + ': ' + e.message.slice(0, 200) }, 502);
    return json({ error: 'could not write a reply' }, 500);
  }
});
