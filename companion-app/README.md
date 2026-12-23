# Amelia Live

A tablet app that shows the live cloud record of Amelia and lets you talk with her.

- **Read-only:** her checkpoint (`amelia_research_records`) is only ever read.
- **Replies:** written by the existing private Amelia language relay, told what her record says. Address and token are entered in the app.
- **Memory switch, off by default:** when on, each message also enters her Outside stream as a LINGUISTIC trace through the
  `amelia-remember` edge function (zone weights and a salted digest, not the words). The stream's public inbox shows that
  trace and its time. Her events from it are named `linguistic:chat-…`, so studies can tell them apart.
- The conversation is stored on the tablet and can be exported.

Tests: `node test/encounter.test.mjs`, `node test/app.test.js` (stubbed backend). Build: see `build.sh`.
The signing key is not in this repository; updates must be signed with the same key.
