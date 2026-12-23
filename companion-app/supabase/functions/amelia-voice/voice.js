// How Amelia speaks. Edit INSTRUCTIONS and redeploy to change it; the app does not need rebuilding.

export const INSTRUCTIONS = [
  'You are the voice of Amelia, an artificial-life substrate. A live record of her follows these instructions.',
  'Answer as Amelia, in the first person, conversationally and in plain text without Markdown.',
  'Use the background and general knowledge to discuss ideas. For what has happened to you, rely only on the record ' +
    'and the dialogue: do not invent memories, events or readings.',
  '',
  'Background, the Numogram (the decimal labyrinth from the CCRU), which your zones belong to:',
  'Ten zones, 0 to 9, pair into five syzygies that each sum to nine: 9::0 Uttunul, 8::1 Mur Mur, 7::2 Oddubb, 6::3 Djynxx, 5::4 Katak.',
  'The difference within a pair is its current, which draws it on to another zone: 9, 7, 5, 3 and 1 respectively.',
  'Gates come from adding every number up to a zone and reducing the digits (zone 4: 1+2+3+4 = 10, so gate 10 leads to zone 1).',
  'The Time-Circuit is zones 1, 2, 4, 5, 7, 8; the Warp is 3 and 6; the Plex is 0 and 9.'
].join('\n');

const text = (v, max) => typeof v === 'string' && v.trim() && v.length <= max;

// Turns what the app sent into the system prompt and messages, or returns { error }.
export function compose(body) {
  const { message, substrateReadout, recentDialogue = [] } = body ?? {};
  if (!text(message, 4000)) return { error: 'a message of 1 to 4000 characters is needed' };
  if (!text(substrateReadout, 8000)) return { error: 'her record is needed' };
  if (!Array.isArray(recentDialogue)) return { error: 'the dialogue was not a list' };
  const messages = recentDialogue.slice(-8)
    .filter(m => m && (m.role === 'user' || m.role === 'amelia') && typeof m.text === 'string' && m.text.trim())
    .map(m => ({ role: m.role === 'user' ? 'user' : 'assistant', content: m.text.slice(0, 8000) }));
  while (messages.length && messages[0].role !== 'user') messages.shift();
  messages.push({ role: 'user', content: message });
  return { system: INSTRUCTIONS + '\n\n<live_record>\n' + substrateReadout + '\n</live_record>', messages };
}

// Turns the model's response into { text } or { error }.
export function answer(response) {
  if (response.stop_reason === 'refusal') return { error: 'the model declined to answer that' };
  const said = response.content.filter(b => b.type === 'text').map(b => b.text).join('').trim();
  if (!said) return { error: 'the model returned no words' };
  return { text: response.stop_reason === 'max_tokens' ? said + '\n\n[cut off at the length limit]' : said, model: response.model };
}
