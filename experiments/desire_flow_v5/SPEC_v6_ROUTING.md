# Specification v6: output = flow (DRAFT, approved in direction, not yet sealed)

Status: draft for the record. Decisions (a) and (a) approved by the author. Not sealed: no registration
uses v6 until this file is committed as part of a registration seal.

## What changes from v5

In v5 the output tuple was `[raw[0]]` followed by routing-system transitions. The desire walk's later
choices `raw[1:]` were discarded when processing was on. In v6 they are the destinations of the flow.

## Rule

1. Desire walk, unchanged: s0 uniform over the ten zones; s1, s2, s3 drawn with probability proportional
   to W_t[s_{k-1}][j] + eps (W_t = W_d + W_p at the start of the event).
2. Gate graph: the 25 non-loop directed gates of the canonical arrangement (`flow5._orange_edges`, with
   i != j), each with canonical weight w. Self-loops are not used for routing.
3. Segment route R(a, b):
   - If a == b: the route is (a,). Nothing is appended.
   - Else, consider every shortest gate path from a to b (fewest gates). Choose the one with the largest
     sum over its gates of (w + W_p[gate]). Ties: the lexicographically smallest node sequence.
   - If no gate path from a to b exists: the route is the direct jump (a, b). The jump is **non-gated**:
     it adds nothing to W_p and is counted separately.
4. Output: item = [s0]; for k = 1, 2, 3: item += R(s_{k-1}, s_k)[1:]. The output is the flow: every zone
   visited, including intermediate zones. Its length is variable.
5. Recording: each gate traversed in a route adds kappa = 1.0 to W_p at that gate, once per traversal.
   Routes for one event are chosen with W_p as it stood at the start of the event.
6. Viability: unchanged in definition. Every adjacent pair (a, b) in the output must have W_d[a][b] >= theta.
   Consecutive identical zones cannot occur, so every adjacent pair is a real step (gate or jump).
7. Novelty: the full output tuple has not occurred earlier in the run.
8. Desire's endorsement step, event rule and intensity are unchanged. Route choice uses no random draws, so
   desire's random stream is consumed exactly as in v5.
9. With processing off (`proc = none`), the output is the raw walk, as in v5.

## Consequences the registrations must carry

- The Numogram transition tensor no longer routes outputs. It stays in the pinned code and is unused by v6.
- The route tie-break uses W_p, so the record (and the stream, if present) can shape routes. This is the path
  by which a readback can be tested.
- Output length varies. A flow of length 1 (all four desire targets equal) is viable vacuously; its count is
  reported.
- Per run, report: gate steps, non-gated jumps, mean flow length, length-1 flows, events, viable, novel,
  novel viable, distinct outputs.

## Checks before any registration

- `proc = none` reproduces `flow5.run(seed, True, 'none')` on event, viable and novel-viable counts.
- Every gate step lies on a gate; every jump is between a pair with no gate path.
- W_p increments equal gate traversals.
- Deterministic across repeated runs.
