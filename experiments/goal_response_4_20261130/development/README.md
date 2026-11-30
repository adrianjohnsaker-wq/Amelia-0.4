# GOAL-RESPONSE-4 development looks (unregistered; they enter no result)

Hidden-label study: can the interface find the four cue policies without the policy labels, from the population's answers and its own field evidence?

Design of the look (see `hmm_mix.py`): the population's answers are observed in training, as in GOAL-RESPONSE-3, and only the policy label is hidden. Four Markov tables P_k(x_t | x_{t-1}, y_t) (GOAL-RESPONSE-3's back-off, alpha 32) are fitted by EM on 600 unlabelled training episodes; the readout is the mixture's causal predictive for the population's next answer, with the class posterior updated by the interface's field evidence (the GOAL-RESPONSE-3 filter). Validation 200 episodes (choice of K), test 200 episodes (the readouts). The regenerated events are the 0.4 Numogram's own, from GOAL-RESPONSE-3's training seeds (used here only as a development set).

| Readout (test, 200 episodes; bits a step over steps 2 to 24) | Value |
|---|---|
| Habit | 3.158 |
| Single unlabelled model (K = 1) | 3.000 |
| Unlabelled mixture (K = 4, EM) | 2.914 |
| Labelled ceiling (K = 4, true labels, same model) | 2.897 |

- The labelled ceiling reproduces GOAL-RESPONSE-3's field reader (2.83 to 2.90 at 200 labelled episodes), which is the pipeline check.
- Mixture minus single: **−0.086 bits a step, 95% episode-cluster bootstrap [−0.109, −0.062]**. The labelled ceiling is 0.017 bits better than the unlabelled mixture; the mixture recovers most of what the labels would give.
- **But the content-scrambled partner (the same answers in another order) gives nearly the same gain: −0.064 [−0.091, −0.036].** The difference, live minus scrambled, is −0.022 [−0.049, +0.005]: not clear. So most of the class structure the mixture finds is in the distribution of answers, not in their timing. That is the first thing a registered version must test.
- Recovery (hindsight classes from the field evidence, matched after the fact): ARI 0.363; matched accuracy 0.565 against a permutation null of 0.306 (95th percentile 0.335). Class sizes 19, 78, 60, 43 against 50 each.
- Choice of K on validation (bits a step): K = 1 2.914, 2 2.793, 3 2.806, 4 2.796, 5 2.814. K = 2 and K = 4 tie. So the number of partners is not identified by the likelihood; the registered design should fix K = 4 (the designed number of policies) and report the curve.
- EM check: the observed-answer EM does not increase the penalised likelihood monotonically; the largest decrease is 0.04 nats in 26,000 (1e-6 relative), from the hierarchical back-off update, which is an approximate M-step. Disclosed; the registered version reports the trace.
- **A first version failed and is not used.** Treating the answers as hidden, learned only from the field evidence, gave a single model at 4.29 bits, worse than uniform (3.32): that fit did not work, and I did not establish whether it was the data or a bug. The registered design uses observed answers in training, which is how GOAL-RESPONSE-3 learned its table. Learning the population from the interface's field alone is a harder study and is not registered here.

Files: `hidden_prototype.py` and `hidden_prototype2.py` (the first, latent-answer look; kept for the record), `hmm_mix.py` (the observed-answer look: `cache`, `run`), `hmm_mix_output.json`, `gr4_bootstrap_diagnostics.py` (the intervals and the chance baseline).
