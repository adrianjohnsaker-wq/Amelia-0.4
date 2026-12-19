"""Exploratory audit (not registered): why does a ruptured recipient reach prophecy more often?
Re-runs the first N eligible seeds of the sealed INTRON-RESID-3 results (same harness, imported unchanged) in the prophecy-alone arms
(PROPH) and the all-Chrono arms (CONLY), intact and ruptured, and reads every action of the recipient after the contact:
  silent     the interpreter treated the action as a no-op (digit_nop event), i.e. the digit sat inside a closed intron;
  op         the opcode the (zone, digit) pair decodes to at that moment, whether or not it ran;
  cf_silent  the same action decoded with the stop codon in the OTHER state (intact genome ruptured, or ruptured genome restored),
             so 'exposed by rupture' = ruptured world, action not silent, but silent with the stop restored.
Nothing is drawn or changed; the audit only reads the event logs, and checks that the re-run hash equals the stored one."""
import copy, json, lzma, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, '/home/user/Amelia-0.4/experiments/cybergothic_introresid3')
import resid3_world as W
from digit_world import decode
R = W.R; T = R.T; create_world = R.create_world; digest = R.digest
N = int(sys.argv[1])
ref = [r for r in json.loads(lzma.decompress(open('/home/user/Amelia-0.4/experiments/cybergothic_introresid3/results/introresid3.json.xz', 'rb').read())) if r['eligible']][:N]
ARMS = ('intact_PROPH', 'ruptured_PROPH', 'intact_CONLY', 'ruptured_CONLY')


def one(r):
    seed = r['seed']
    screen = create_world(seed); screen.advance(until_time=180.)
    sel = T.select_event(screen.log)
    replay = create_world(seed, R.ResidWorld); replay.pause_action = sel['action']
    try: replay.advance(until_time=180.)
    except T.PauseAction as ex: pending = ex.ident
    t0 = replay.now
    stop0 = sel['span']['stop'] + 3          # the 3-digit payload enters at or before the stop codon
    out = {'seed': seed, 'agree': 0, 'arms': {}}
    for arm in ARMS:
        stop, key = arm.split('_')
        w = copy.deepcopy(replay); w.suppressed_set = R.SETS[key]
        w.intervention = {**sel, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        mark = [i for i, e in enumerate(w.log) if e['event'] == 'trial_contact'][0] + 1
        w.advance(until_time=t0 + 24.)
        out['agree'] += digest(w.log) == r['arms'][arm]['event_sha256']
        tgt = sel['target']; ev = w.log[mark:]
        nops = {e['action'] for e in ev if e['event'] == 'digit_nop' and e['agent'] == tgt}
        rows = []
        for e in ev:
            if e['event'] != 'execute' or e['agent'] != tgt: continue
            g, ip, z = e['genome'], e['ip'], e['zone']
            silent = e['action'] in nops
            cf = None
            if stop0 + 2 <= len(g):
                if stop == 'ruptured' and g[stop0:stop0 + 2] == '00':
                    cf = decode(g[:stop0] + '09' + g[stop0 + 2:], ip, z, 'self')['nop']
                elif stop == 'intact' and g[stop0:stop0 + 2] == '09':
                    cf = decode(g[:stop0] + '00' + g[stop0 + 2:], ip, z, 'self')['nop']
            rows.append((silent, e['opcode'], cf, e['digit'] if 'digit' in e else e['operand']))
        fc = sum(1 for e in ev if e['event'] == 'prophecy' and e.get('agent') == tgt)
        out['arms'][arm] = {'rows': rows, 'forecasts': fc}
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        res = list(pool.map(one, ref))
    agree = sum(r['agree'] for r in res)
    print('re-run event hashes equal stored:', agree, 'of', len(res) * len(ARMS))
    summary = {}
    for arm in ARMS:
        c = Counter()
        for r in res:
            a = r['arms'][arm]; c['recipients'] += 1; c['forecasts'] += a['forecasts']
            for silent, op, cf, d in a['rows']:
                c['actions'] += 1
                c['silent'] += silent
                c['nonsilent'] += not silent
                if op == 'prophecy':
                    c['would_be_prophecy'] += 1
                    c['prophecy_run' if not silent else 'prophecy_silent'] += 1
                if cf is not None:
                    c['cf_known'] += 1
                    if arm.startswith('ruptured') and not silent and cf:
                        c['exposed_by_rupture'] += 1
                        if op == 'prophecy': c['exposed_prophecy'] += 1
                    if arm.startswith('intact') and silent and not cf:
                        c['would_expose'] += 1
                        if op == 'prophecy': c['would_expose_prophecy'] += 1
        summary[arm] = dict(c)
        print(arm, dict(c))
    json.dump({'summary': summary, 'rows': {r['seed']: {a: r['arms'][a] for a in ARMS} for r in res}}, open('exposure_audit_rows.json', 'w'))
