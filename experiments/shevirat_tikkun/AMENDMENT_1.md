# Preregistration amendment 1 (before data collection)

**Date:** 2026-12-06 UTC  
**Applies to:** Branch 1 graph construction in preregistration v1.0.  
**Data status:** no confirmatory or smoke outcomes have been generated.

While implementing the registered edge list, two of the five Numogram syzygy links were found to duplicate Golden Dawn paths under the fixed 0–9 node mapping: `(3,6)` duplicates path 21 and `(4,5)` duplicates path 22. The original v1.0 wording called the graph simple and required duplicate links to be rejected, which is incompatible with retaining all five predeclared syzygies as separate checks.

The corrected v1.1 specification keeps all 27 link records as a loopless multigraph, including the two parallel-link pairs. Degree-preserving randomization likewise operates on 27 edge records, preserves the degree multiset, allows parallel links, and rejects self-loops/disconnected results. This preserves the registered node count, parity count, rate, and all five syzygy pairings while correcting the random-graph null.

The byte-code checks represent each syzygy as a graph link whose parity symbol is the XOR of its endpoint bytes. They do not impose numeric `i + (9-i) = 9` on arbitrary byte payloads. Branch 2's PN analysis is the only registered branch testing complement-pair arithmetic over digit labels. Interpretation of Branch 1 is therefore limited to graph topology and erasure recovery.

No sample size, outcome, or statistical rule changed. This amendment was recorded before any data run; all confirmatory seeds remain unused.
