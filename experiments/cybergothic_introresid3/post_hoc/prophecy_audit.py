"""Exploratory audit (not registered): what happens to the recipient's prophecy forecasts in INTRON-RESID-3's PROPH and NOPROPH arms.
Re-runs the first N eligible seeds of the sealed RESID-3 results with the same harness and reads the event log after the contact."""
import copy, json, lzma, sys, os
sys.path.insert(0, '/home/user/Amelia-0.4/experiments/cybergothic_introresid3')
import resid3_world as W
R = W.R; T = R.T; create_world = R.create_world; digest = R.digest
N = int(sys.argv[1])
ref = [r for r in json.loads(lzma.decompress(open('/home/user/Amelia-0.4/experiments/cybergothic_introresid3/results/introresid3.json.xz', 'rb').read())) if r['eligible']][:N]
ARMS = ('intact_PROPH', 'ruptured_PROPH', 'intact_NOPROPH', 'ruptured_NOPROPH')
tot = {a: dict(n=0, survived=0, forecasts=0, success=0, failure=0, cancelled=0, deaths_failed_prophecy=0, deaths_other=0, recipients_with_forecast=0, energy_spent=0.0) for a in ARMS}
agree = 0
for r in ref:
    seed = r['seed']
    screen = create_world(seed); screen.advance(until_time=180.)
    sel = T.select_event(screen.log)
    replay = create_world(seed, R.ResidWorld); replay.pause_action = sel['action']
    try: replay.advance(until_time=180.)
    except T.PauseAction as ex: pending = ex.ident
    t0 = replay.now
    for arm in ARMS:
        stop, key = arm.split('_')
        w = copy.deepcopy(replay); w.suppressed_set = R.SETS[key]
        w.intervention = {**sel, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        mark = [i for i, e in enumerate(w.log) if e['event'] == 'trial_contact'][0] + 1
        w.advance(until_time=t0 + 24.)
        long = T.follow(w, sel, mark, 24.)
        agree += digest(w.log) == r['arms'][arm]['event_sha256']
        tgt = sel['target']; ev = w.log[mark:]
        fc = [e for e in ev if e['event'] == 'prophecy' and e.get('agent') == tgt]
        ids = {e['prophecy'] for e in fc}
        a = tot[arm]; a['n'] += 1; a['survived'] += bool(long['survived']); a['forecasts'] += len(fc); a['recipients_with_forecast'] += bool(fc)
        a['success'] += sum(1 for e in ev if e['event'] == 'prophecy_success' and e['prophecy'] in ids)
        a['failure'] += sum(1 for e in ev if e['event'] == 'prophecy_failure' and e['prophecy'] in ids)
        a['cancelled'] += sum(1 for e in ev if e['event'] == 'prophecy_cancelled' and e['prophecy'] in ids)
        for e in ev:
            if e['event'] == 'death' and e.get('agent') == tgt:
                a['deaths_failed_prophecy' if e['cause'] == 'failed_prophecy' else 'deaths_other'] += 1
print('re-run event hashes equal stored:', agree, 'of', len(ref) * len(ARMS))
for arm, a in tot.items(): print(arm, a)
