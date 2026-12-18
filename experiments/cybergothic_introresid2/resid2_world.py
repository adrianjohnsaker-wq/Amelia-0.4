"""INTRON-RESID-2 harness: INTRON-RESID-1's world (imported unchanged) with *sufficiency* sets, where every operation is suppressed in the recipient
EXCEPT one family.  Sets: D (dangerous three; the anchor), CONLY (only the five Chrono operations run), ZONLY (only the five Zino operations run),
AONLY (only invert and corrupt run), ALL (nothing runs; ceiling anchor).  The dangerous operations are suppressed in every arm.  No random draw."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_introresid'))
import resid_world as R

ALL_OPS, DANGEROUS, CHRONO, ZINO, AMPY2 = R.ALL_OPS, R.DANGEROUS, R.CHRONO, R.ZINO, R.AMPY2
SETS2 = {'D': DANGEROUS, 'CONLY': ALL_OPS - CHRONO, 'ZONLY': ALL_OPS - ZINO, 'AONLY': ALL_OPS - AMPY2, 'ALL': ALL_OPS}
R.SETS.update({k: v for k, v in SETS2.items() if k not in R.SETS})
assert all(R.SETS[k] == v for k, v in SETS2.items())
STOPS = ('intact', 'ruptured')
ARMS2 = tuple(f'{s}_{k}' for s in STOPS for k in SETS2)


def run_seed(seed, arms=ARMS2):
    return R.run_seed(seed, arms)
