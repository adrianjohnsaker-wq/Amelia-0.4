"""Gate (run once per topology, CG_TOPOLOGY set before the call): for 10 eligible seeds from a fixed start, (1) the natural_execute branch reproduces the original ecology exactly
(event-log equal to the unbranched world run to the same time, as CAN-2's worker asserts); (2) with suppression on, none of the founder's dangerous opcodes is executed;
(3) the forced-active execute branch differs from the natural one in at least 7 of the 10 populations (the intervention does something; in a population where the two branches
coincide the intervention changed nothing, which the analysis treats as protection 0)."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mech_r7 as M
from experiment import BranchWorld
from pilot_stop_screen import create_world
ok = True; checked = 0; seed = 50001; n_diff = 0
while checked < 10:
    seed += 1
    screen = create_world(seed, BranchWorld); screen.stop_when_graft = True; screen.advance(until_time=180.)
    if not screen.shadow.grafts: continue
    t0 = screen.shadow.grafts[0]['dispatch'][0]
    screen.stop_when_graft = False; screen.advance(until_time=t0 + 48.)
    rec = M.run_seed(seed, arms=('natural_execute',))
    # run_seed does not return the log; recompute the natural log hash from the screen and compare to the branch hash
    from reactor import digest
    same = rec['arms']['natural_execute']['event_sha256'] == digest(screen.log)
    rec2 = M.run_seed(seed)
    sup_ok = all(rec2['arms'][a]['dangerous_executed'] == 0 for a in ('natural_suppress', 'active_suppress'))
    differs = rec2['arms']['active_execute']['event_sha256'] != rec2['arms']['natural_execute']['event_sha256']
    ok &= same and sup_ok; n_diff += differs; checked += 1
    print(seed, 'natural reproduces:', same, '| suppression complete:', sup_ok, '| active differs:', differs)
ok &= n_diff >= 7; print('active branch differs in', n_diff, 'of 10'); print('topology', M.T.MODE, 'GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
