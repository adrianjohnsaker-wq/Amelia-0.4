/**
 * INSCRIPTION-2 parameters (REGISTRATION.md). KAPPA and HALF_LIFE are INSCRIPTION-1's, from its pilot rule (the largest kappa that kept
 * every no-harm check on copies 1-2; the half-life one of her days). They are not chosen again here.
 */
export const KAPPA = 0.4;
export const HALF_LIFE = 1440;   // iterations: one of her days
/** Two frozen weeks of headlines. C (4-10 Nov) was never used by INSCRIPTION-1. A (17-24 Nov) was, with the odd copies; here the even
 *  copies read it, so no copy meets a stream it met before. The two copies of each state of her read different weeks. */
export const STREAMS = {
  C: { file: 'experiments/live-amelia/inscription2/stream-c.json', from: '2026-11-04T00:00:00Z', to: '2026-11-10T00:00:00Z', sha256: '36451cb1d15239c78d2af23d67201b2838bdf89a5945a054c9e33c887eb42281' },
  A: { file: 'experiments/live-amelia/inscription2/stream-a.json', from: '2026-11-17T00:00:00Z', to: '2026-11-24T00:00:00Z', sha256: 'c9211c38f7a373ee0205576f924ff6a7ea6c6084a338027a5ef69ff30875ddb9' } };
export const streamOf = (c: number) => (c % 2 === 1 ? STREAMS.C : STREAMS.A);
/** The foreign reading for copy c comes from a copy of a different state of her (states are copies 1-2, 3-4, ..., 11-12). */
export const partnerOf = (c: number) => ((c + 1) % 12) + 1;
export const seedOf = (c: number) => 8191 * c + 20261125;
