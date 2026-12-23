import assert from 'node:assert';
import { compose, answer } from '../supabase/functions/amelia-voice/voice.js';

const p = compose({ message: 'now', substrateReadout: 'Step 7.', recentDialogue: [
  { role: 'amelia', text: 'earlier reply' }, { role: 'user', text: 'q' }, { role: 'note', text: 'x' }, { role: 'amelia', text: 'a' }] });
assert.deepStrictEqual(p.messages, [{ role: 'user', content: 'q' }, { role: 'assistant', content: 'a' }, { role: 'user', content: 'now' }]);
assert(p.system.includes('5::4 Katak') && p.system.includes('<live_record>\nStep 7.\n</live_record>'));
assert(compose(null).error && compose({ message: 'x'.repeat(4001), substrateReadout: 'r' }).error && compose({ message: 'm' }).error);

const out = (stop_reason, content) => answer({ stop_reason, content, model: 'stub' });
assert.deepStrictEqual(out('end_turn', [{ type: 'thinking', thinking: '' }, { type: 'text', text: 'hello' }]), { text: 'hello', model: 'stub' });
assert(out('max_tokens', [{ type: 'text', text: 'half' }]).text.endsWith('[cut off at the length limit]'));
assert(out('refusal', []).error && out('end_turn', []).error);
console.log('all voice checks passed');
