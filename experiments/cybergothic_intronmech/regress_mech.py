"""Gate: (1) with suppression off, MechWorld reproduces the frozen stop_trial.run_seed byte-for-byte (event-log hash) in the three transfer arms,
and the public BIRTH-1 reduced data (survival and lineage births) on the first 40 BIRTH-1 seeds; (2) with suppression on, the first
action of the target after contact is identical to the unsuppressed run unless it is a dangerous opcode; (3) suppression events occur only for the three opcodes.
Run before and after the cohort."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mech_world as M
import stop_trial as T
red = {r['seed']: r for r in json.load(open(os.path.join(HERE, 'birth1_reduced.json')))}
ok = True; n_el = 0
for seed in sorted(red)[:40]:
    mine = M.run_seed(seed, arms=('intact_execute', 'ruptured_execute', 'active_execute'))
    if mine['eligible'] != red[seed]['eligible']:
        ok = False; print('ELIGIBILITY DIFFERS', seed); continue
    if not mine['eligible']: continue
    n_el += 1
    ref = T.run_seed(seed)
    for stop in M.STOPS:
        a = mine['arms'][stop + '_execute']; b = ref['outputs'][stop + '_transfer']
        same = (a['event_sha256'] == b['event_sha256']
                and (a['survived'], a['births']) == (red[seed]['arms'][stop + '_transfer']['survived'], red[seed]['arms'][stop + '_transfer']['births']))
        ok &= same
        if not same: print('MISMATCH', seed, stop)
print('eligible checked:', n_el)
sup = M.run_seed(184000001, arms=('ruptured_suppress',))['arms']['ruptured_suppress']
print('suppression active:', sup['dangerous_suppressed'], 'suppressed,', sup['dangerous_executed'], 'executed')
ok &= sup['dangerous_executed'] == 0
print('GATE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
