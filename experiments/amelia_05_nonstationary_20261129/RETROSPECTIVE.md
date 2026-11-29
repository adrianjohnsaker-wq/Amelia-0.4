# Retrospective: the earlier 45 Mesh route changes

This is a post-hoc analysis of the previously completed stationary 80-session Jevon run. It was performed before the nonstationary evaluation and does not enter that evaluation.

The earlier 45/480 one-step Mesh-versus-AQ route changes occurred in **35/80 sessions**: 25 sessions had one changed turn, 10 had two, and 45 had none. The original held-out primary comparison, 72/80 for Amelia–Numogram versus 73/80 for the matched linguistic reader, remains unchanged.

| Session group | Sessions | Amelia next response | Amelia hidden goal | Linguistic hidden goal |
|---|---:|---:|---:|---:|
| At least one Mesh route change | 35 | 31/35 | 6/35 | 14/35 |
| No Mesh route change | 45 | 41/45 | 14/45 | 12/45 |

The observed session-level mutual information between **any** Mesh route change and final Amelia goal correctness was approximately **0.019 bits**. Fisher's exact two-sided p-value for this post-hoc table is approximately **0.197**. Neither quantity determines whether a route change caused success or failure: source histories, geometries and routes differed between the groups, and the grouping was not randomised. The nonnegative plug-in mutual information is upward-biased in small samples.

There was no goal rupture in the earlier experiment, and it did not produce a turn-by-turn recovery series. Therefore the original 45 turns cannot answer whether Mesh changes spiked after a rupture or preceded recovery. The new protocol measures those quantities prospectively on held-out source worlds while keeping turns clustered within sessions.

The archived evidence is in the previous result branch and the separately preserved `AMELIA_JEVON_INTERFACE_RESULTS_AND_EVIDENCE_2026-11-29.zip` package. Original run: https://github.com/adrianjohnsaker-wq/Amelia-0.4/actions/runs/46256594401
