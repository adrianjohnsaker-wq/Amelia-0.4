"""INTRON-RESID-3 harness: INTRON-RESID-1's world (imported unchanged) with single-operation sets inside the Chrono family.  The dangerous three are suppressed
throughout.  Sets: FREEZE, REPLAY, PROPH (prophecy), DELAY, RECALL (every operation suppressed EXCEPT that one, so it alone runs: sufficiency);
NOFREEZE, NOREPLAY, NOPROPH, NODELAY, NORECALL (the other four Chrono operations run and that one is suppressed, with all non-Chrono operations suppressed:
necessity within the family); CONLY (all five Chrono operations run; the RESID-2 anchor).  No random draw."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_introresid'))
import resid_world as R

ALL_OPS, CHRONO = R.ALL_OPS, R.CHRONO
OPS = {'FREEZE': 'freeze', 'REPLAY': 'replay', 'PROPH': 'prophecy', 'DELAY': 'delay', 'RECALL': 'recall'}
SETS3 = {k: ALL_OPS - {op} for k, op in OPS.items()}
SETS3.update({'NO' + k: ALL_OPS - (CHRONO - {op}) for k, op in OPS.items()})
SETS3['CONLY'] = ALL_OPS - CHRONO
R.SETS.update({k: v for k, v in SETS3.items() if k not in R.SETS})
assert all(R.SETS[k] == v for k, v in SETS3.items())
STOPS = ('intact', 'ruptured')
ARMS3 = tuple(f'{s}_{k}' for s in STOPS for k in SETS3)


def run_seed(seed, arms=ARMS3):
    return R.run_seed(seed, arms)
