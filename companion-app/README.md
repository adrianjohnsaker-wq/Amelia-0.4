# Amelia Live

A tablet app that shows the live cloud record of Amelia and lets you talk with her.

- **Read-only:** her checkpoint (`amelia_research_records`) is only ever read.
- **Replies:** written by the `amelia-voice` edge function, told what her record says. It needs the secret
  `ANTHROPIC_API_KEY` in Supabase (Edge Functions, Secrets) and uses the app's sign-in: the app holds no key. Her
  instructions are in `supabase/functions/amelia-voice/voice.js`; changing them needs a redeploy, not a new app.
- **Memory switch, off by default:** when on, each message also enters her Outside stream as a LINGUISTIC trace through the
  `amelia-remember` edge function (zone weights and a salted digest, not the words). The stream's public inbox shows that
  trace and its time. Her events from it are named `linguistic:chat-…`, so studies can tell them apart.
- The conversation is stored on the tablet and can be exported.

Tests: `node test/encounter.test.mjs`, `node test/voice.test.mjs`, `node test/app.test.js` (stubbed backend). Build: see `build.sh`.
The signing key is not in this repository; updates must be signed with the same key.
