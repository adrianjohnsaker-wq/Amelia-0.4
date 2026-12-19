"""INTRON-RESID-7 harness: INTRON-RESID-5's three research interventions on the engine that carries the topology switch (CG_TOPOLOGY = hybrid | canonical).  INTRON-RESID-6's world (imported, which imports the trial module of the older engine unchanged) with three research interventions, each applied to the
recipient only, after the contact, and none drawing a random number:
  NOKILL  a forecast of the recipient that expires unmet is removed and logged but does not kill its owner (the 0.4 energy stake is still paid at the forecast);
  PCAP    the recipient may execute only n prophecy operations (n = the number the intact recipient executed in the same population); the other four Chrono
          operations run uncapped; every later prophecy operation is skipped before its random draw, exactly as a suppressed operation is;
  ALT     the rupture edit is 09 -> 90 (signature kept) instead of 09 -> 00, run only where the three transferred digits are then active.
Every arm runs with the five Chrono operations running and everything else suppressed (INTRON-RESID-2's CONLY set)."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_introresid6'))
import resid6_world as R          # puts the CAN-2 engine (topology from CG_TOPOLOGY) first on the path and imports the older engine's stop_trial
import stop_trial as T
from digit_world import decode
from legacy_engine import signature
from pilot_stop_screen import create_world
from reactor import digest

ALL_OPS, CHRONO = R.ALL_OPS, R.CHRONO
CONLY = ALL_OPS - CHRONO
SETS = dict(R.SETS); SETS['CONLY'] = CONLY
TOPO = R.TOPO

ARMS7 = ('intact_CONLY', 'ruptured_CONLY', 'intact_NOKILL', 'ruptured_NOKILL', 'ruptured_PCAP', 'ruptured_ALT')
ALT_EDIT = '90'


class WagerWorld(R.ResidWorld):
    def __init__(self, *args, **kwargs):
        self.nokill = False
        self.prophecy_cap = None      # None: no cap
        self.prophecy_seen = 0
        self.alt_edit = None          # None: the standard 09 -> 00 rupture
        self.nonlethal_failures = 0
        super().__init__(*args, **kwargs)

    def _is_recipient(self, ident):
        p = self.intervention
        return p is not None and self.intervention_applied and ident == p['target']

    def execute(self, agent, op, operand):
        if (self.prophecy_cap is not None and op == 'prophecy' and self._is_recipient(agent.ident)
                and self._silent_id != agent.ident and op not in self.suppressed_set):
            if self.prophecy_seen >= self.prophecy_cap:
                self.suppressed[op] = self.suppressed.get(op, 0) + 1
                self.emit('op_suppressed', agent=agent.ident, zone=agent.zone, opcode=op, operand=operand)
                return
            self.prophecy_seen += 1
        return super().execute(agent, op, operand)

    def expire_forecast(self, ident):
        f = self.forecasts.get(ident)
        if self.nokill and f is not None and self._is_recipient(f.agent):
            del self.forecasts[ident]
            self.nonlethal_failures += 1
            self.emit('prophecy_failure', prophecy=ident, agent=f.agent, zone=f.zone, target=f.target, lethal=False)
            return
        return super().expire_forecast(ident)

    def infect(self, attacker, target):
        p = self.intervention
        if (self.alt_edit is None or p is None or self.intervention_applied or self.actions != p['action'] or
                attacker.ident != p['attacker'] or target.ident != p['target'] or
                target.ip != p['target_ip'] or target.genome != p['before']):
            return super().infect(attacker, target)
        # The same contact as T.TrialWorld.infect, with the stop codon rewritten to alt_edit instead of 00.
        payload = (attacker.genome + attacker.genome)[attacker.ip:attacker.ip + 3]
        assert payload == p['payload'] and attacker.ip == p['attacker_ip']
        old = target.genome; stop = p['span']['stop']
        assert old[stop:stop + 2] == '09' and p['arm'].startswith('ruptured_') and not p['arm'].endswith('_exposure')
        edited = old[:stop] + self.alt_edit + old[stop + 2:]
        assert len(edited) == len(old) and signature(edited) == signature(old)
        target.genome = edited
        success = super(T.TrialWorld, self).infect(attacker, target)
        assert success
        transmitted = target.genome
        assert transmitted == edited[:target.ip] + payload + edited[target.ip:]
        self.intervention_applied = True
        self.emit('trial_contact', arm=p['arm'], attacker=attacker.ident, target=target.ident, zone=target.zone, target_ip=target.ip, stop=stop,
                  payload=payload, before=old, edited=edited, transmitted=transmitted, after=target.genome,
                  actual_contact_performed=True, recipient_insertion_removed=False)
        return True


def alt_opens(selection):
    """Does the 09 -> 90 edit leave all three transferred digits active (as 09 -> 00 does by eligibility)?"""
    before, ip, stop, zone, payload = selection['before'], selection['target_ip'], selection['span']['stop'], selection['zone'], selection['payload']
    edited = before[:stop] + ALT_EDIT + before[stop + 2:]
    if signature(edited) != signature(before):
        return False
    after = edited[:ip] + payload + edited[ip:]
    return not any(decode(after, j, zone, 'self')['nop'] for j in range(ip, ip + 3))


def run_seed(seed, prophecy_cap_override=None, arms=ARMS7):
    screen = create_world(seed); screen.advance(until_time=180.)
    selection = T.select_event(screen.log)
    if selection is None:
        return {'seed': seed, 'eligible': False, 'topology': TOPO.MODE}
    replay = create_world(seed, WagerWorld)
    replay.pause_action = selection['action']
    try:
        replay.advance(until_time=180.)
    except T.PauseAction as ex:
        pending = ex.ident
    else:
        raise AssertionError('screened action was not found in replay')
    assert pending == selection['attacker']
    t0 = replay.now; initial = digest(replay.snapshot())
    opens = alt_opens(selection)
    out = {}; n = None
    for arm in arms:
        stop, key = arm.split('_')
        if key == 'ALT' and not opens:
            continue
        w = copy.deepcopy(replay)
        assert digest(w.snapshot()) == initial
        w.suppressed_set = SETS['CONLY']
        if key == 'NOKILL': w.nokill = True
        if key == 'PCAP': w.prophecy_cap = n if prophecy_cap_override is None else prophecy_cap_override
        if key == 'ALT': w.alt_edit = ALT_EDIT
        w.intervention = {**selection, 'arm': stop + '_transfer'}
        w.act(w.agents[pending])
        if not w.intervention_applied:
            raise AssertionError('chosen natural infection was not encountered')
        marks = [i for i, e in enumerate(w.log) if e['event'] == 'trial_contact']
        assert len(marks) == 1
        mark = marks[0] + 1
        w.advance(until_time=t0 + 24.)
        long = T.follow(w, selection, mark, 24.)
        tgt = selection['target']; ev = w.log[mark:]
        melt = any(e['event'] == 'meltdown' and e['agent'] == tgt for e in ev)
        ids = {e['prophecy'] for e in ev if e['event'] == 'prophecy' and e.get('agent') == tgt}
        out[arm] = {'survived': long['survived'], 'births': long['descendant_births'], 'target_actions': long['target_actions'], 'meltdown': int(melt),
                    'executed': dict(sorted(w.executed.items())), 'suppressed': dict(sorted(w.suppressed.items())),
                    'stop_digits': w.log[marks[0]]['edited'][selection['span']['stop']:selection['span']['stop'] + 2],
                    'forecasts': len(ids), 'forecast_failures': sum(1 for e in ev if e['event'] == 'prophecy_failure' and e['prophecy'] in ids),
                    'failed_prophecy_deaths': sum(1 for e in ev if e['event'] == 'death' and e.get('agent') == tgt and e['cause'] == 'failed_prophecy'),
                    'event_sha256': digest(w.log)}
        if arm == 'intact_CONLY':
            n = w.executed.get('prophecy', 0)
            out[arm]['prophecy_executed'] = n
        if key == 'PCAP':
            out[arm]['cap'] = w.prophecy_cap
    return {'seed': seed, 'eligible': True, 'topology': TOPO.MODE, 'time': t0, 'target': pending, 'alt_opens': opens, 'arms': out}
