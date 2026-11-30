# GOAL-RESPONSE-3: development looks (unregistered; they enter no result)

- `em_hidden_labels.py`, `em_hidden_labels_local_output.json` / `.txt`: **can the four cue policies be recovered without labels?** GOAL-RESPONSE-3 is supervised: its tables are fitted on episodes whose policy is known. This look hides the labels. A mixture of four learned partners (each a table of the population's next answer given its last answer and the cue, with back-off and Dirichlet smoothing of strength 32) is fitted by EM (8 random restarts, 40 iterations, the best by likelihood) on unlabelled training episodes (the local training set of the 30 November rehearsal, absorbing Warp), and its components are compared with the true policies afterwards: accuracy under the best matching of components to policies (chance about 0.25 to 0.3 under that matching) and the adjusted Rand index (0 = chance). *symbols*: the answers are given (the best case for any unsupervised reader). *visible*: only the answers the interface's field could register (answers that are exits of its zone), with a table keyed by the cue alone.

| Unlabelled episodes per policy | symbols: accuracy, adjusted Rand | visible: accuracy, adjusted Rand |
|---|---|---|
| 25 | 0.49, 0.23 | 0.25, 0.00 (one component takes everything) |
| 50 | 0.46, 0.35 | 0.25, 0.00 |
| 100 | 0.51, 0.24 | 0.25, 0.00 |
| 200 | 0.58, 0.33 | 0.42, 0.12 |

At 200 episodes per policy (symbols) the components are: one that takes 187 of the 200 *attend* episodes (with 95 *complement*); one that mixes *complement* (82), *avoid* (20) and *indifferent* (30); two that split *avoid* and *indifferent* between them without telling them apart. So without labels the answers alone single out *attend* (with *complement* split between that component, 95, and the mixed one, 82) and do not separate *avoid* from *indifferent*; through the interface's own field the separation is mostly lost below 800 episodes. One fit on one training set; no interval. It says that the labelled design is the first rung and that a hidden-label study would be a harder one, with these numbers as its floor; it says nothing about what a better mixture, a longer episode or more data would do.
