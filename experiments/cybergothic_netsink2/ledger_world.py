"""Net-sink ledger (REBUILT).  The LIFETIME-5 accounting module (expenditure.py) is in the disabled Amelia---Orange repository.  This module rebuilds an energy ledger on
the engine that is in this repository (the canonical-topology viral-stop world, ../cybergothic_intronmech_r7/engine, create_world unchanged) by intercepting every write to
Agent.energy and attributing it to the engine function that made it (and, for the one combined line in the base `act`, splitting it by its own formula).  The supply schedule
is a reconstruction too: the environment's regime signal reverses its direction every P epochs (P = 2, 12, 48) or never (STABLE); `mirror` flips the starting direction.
Both the ledger categories and the schedule are inferences from the reduced LIFETIME-6 data; netsink2/VALIDATION.md compares them.
Categories (energy per agent-time unit is reported per 1,000):
  SINKS (energy leaves the agents' stock):  metabolism (0.24 per action), furnace (0.04 per action in a furnace zone), heat (0.012 x heat per action), shrapnel, prophecy_stake,
      decoy, ampy_feedback, steering_cost, forage_fee (digit-6/8 probes and orientation), forecast_cost (environment fate commit), vector_cost, salvage (to the vault).
  TRANSFERS (energy moves between agents; zero net):  fission, infection, vector_steal, prophecy_capture, other.
  INCOME: field intake (act line and forage), fate rewards, reconstitution endowment.
  DEATH LOSS: the energy an agent holds when it dies (not a signed entry in the engine)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, '..', 'cybergothic_intronmech_r7', 'engine')
os.environ.setdefault('CG_TOPOLOGY', 'canonical')
sys.path.insert(0, E)
import legacy_engine as L
import topology as TOPO
from pilot_stop_screen import create_world
from digit_world import DigitWorld
from reactor import digest

LEDGER = {}
CTX = {'act': None}


def _add(key, amount):
    LEDGER[key] = LEDGER.get(key, 0.0) + amount


def _get(self): return self._energy


def _set(self, value):
    old = getattr(self, '_energy', None)
    self._energy = value
    if old is None: return
    d = value - old
    if d == 0: return
    f = sys._getframe(1)
    name = f.f_code.co_name
    if name == 'act' and CTX['act'] is not None: key = 'act_line'
    elif name == 'forage': key = 'I_forage_intake' if d > 0 else 'S_forage_fee'
    elif name == 'fission': key = 'T_fission'
    elif name in ('infect', 'deliver_vector'): key = 'T_infection' if name == 'infect' else 'T_vector_steal'
    elif name == 'broadcast': key = 'S_prophecy_stake'
    elif name == 'resolve_forecasts': key = 'T_prophecy_capture'
    elif name == 'execute':
        key = {-0.25: 'S_shrapnel', -0.3: 'S_decoy', -0.12: 'S_ampy_feedback'}.get(round(d, 6), 'T_other_execute')
    elif name == 'mutate_genome': key = 'S_steering_cost'
    elif name == 'environment_step': key = 'I_fate_reward' if d > 0 else 'S_forecast_cost'
    elif name == 'add_agent' or name == '__init__': key = 'I_endowment'
    elif name == 'kill': key = 'S_salvage'
    else: key = 'T_other:' + name
    _add(key, d)


L.Agent.energy = property(_get, _set)


class LedgerWorld(DigitWorld):
    schedule = ('P2', 0)

    def environment_step(self):
        # the assemblage's step with one change: the direction reverses every P epochs (or never), starting direction set by the mirror
        kind, mirror = self.schedule
        P = None if kind == 'STABLE' else int(kind[1:])
        flipped = bool(mirror) ^ (False if P is None else bool((self.environment_epoch // P) % 2))
        old = self.regime.copy(); actual = []
        for z, previous in enumerate(old):
            direction = 1 if z % 2 == 0 else 2
            if flipped: direction = 3 - direction
            draw = self.environment_rng.random()
            actual.append((previous + direction) % 3 if draw < .65 else (previous if draw < .85 else (previous + 3 - direction) % 3))
        # reuse the base method's reveal / learning / commit by temporarily presenting the chosen regime as the base rule's own
        self._forced_actual = actual
        return self._environment_reveal(old, actual)

    def _environment_reveal(self, old, actual):
        # copy of Assemblage.environment_step from the 'for z in range(10)' reveal onward
        for z in range(10):
            previous, new = old[z], actual[z]
            pending = self.pending_futures.pop(z, None)
            if pending is not None:
                owner = self.agents.get(pending["owner"]); payment = 0.
                if owner is not None and owner.zone == z and self.temporal_hold > 0:
                    self.minds[owner.ident]["intent"] = pending["chosen"]; self.minds[owner.ident]["intent_ttl"] = self.temporal_hold
                    self.emit("future_orientation", agent=owner.ident, zone=z, target=pending["chosen"], actions=self.temporal_hold, epoch=self.environment_epoch)
                if owner is not None and owner.zone == z and pending["chosen"] == new:
                    payment = min(.25, self.field[z][new]); self.field[z][new] -= payment; owner.energy += payment
                self.emit("fate_reveal", zone=z, owner=pending["owner"], chosen=pending["chosen"], learned=pending["learned"], persistence=pending["persistence"],
                          actual=new, epoch=self.environment_epoch, reward=round(payment, 9))
            self.transitions_learned[z][previous][new] += 1
            for nutrient in range(3):
                amount = .04 + (.35 if nutrient == new else 0.)
                accepted = min(amount, 2.5 - self.field[z][nutrient]); self.field[z][nutrient] += accepted; self.external_nourishment += accepted
        self.regime = actual; self.environment_epoch += 1
        self.emit("environment", epoch=self.environment_epoch, signals=actual, exogenous_total=round(self.external_nourishment, 9))
        for z in range(10):
            possible = [a for a in self.agents.values() if a.zone == z and a.energy > .5]
            if not possible: continue
            owner = min(possible, key=lambda a: a.ident)
            counts = self.transitions_learned[z][actual[z]]
            best = max(counts); learned = actual[z] if counts[actual[z]] == best else counts.index(best)
            chosen = learned if self.forecast_mode == "learned" else actual[z]
            owner.energy -= self.forecast_cost
            self.minds[owner.ident]["focus"] = chosen
            self.pending_futures[z] = {"owner": owner.ident, "chosen": chosen, "learned": learned, "persistence": actual[z]}
            self.emit("fate_commit", zone=z, owner=owner.ident, chosen=chosen, learned=learned, persistence=actual[z], epoch=self.environment_epoch,
                      mode=self.forecast_mode, cost=self.forecast_cost)
        self.enqueue(self.now + self.environment_period, "environment", 0)

    def act(self, agent):
        z = agent.zone; heat = agent.heat
        _add('act_lines', 1)
        _add('S_metabolism', 0.24); _add('S_heat', 0.012 * heat)
        if z in TOPO.FURNACE: _add('S_furnace', 0.04)
        CTX['act'] = True
        try:
            return super().act(agent)
        finally:
            CTX['act'] = None

    def kill(self, agent, cause):
        _add('D_death_loss', max(0.0, agent.energy)); LEDGER['D_deaths'] = LEDGER.get('D_deaths', 0) + 1
        return super().kill(agent, cause)


def run(seed, schedule, mirror, horizon=360.):
    LEDGER.clear()
    w = create_world(seed, LedgerWorld); w.schedule = (schedule, mirror)
    # exact per-action debit accounting for the combined act line is added by a post-pass over the log (zone and heat are logged per execute)
    w.advance(until_time=horizon)
    return w


def summarise(w, horizon=360.):
    """Per-world ledger in units per 1,000 agent-time, with the quantities that the reduced LIFETIME-6 data also carry."""
    pop = len(w.agents) if False else None
    # agent-time: integral of the living count over the follow-up, from the event ledger (initial living = 36 founders)
    n = w.cfg.initial_agents; last = 0.0; area = 0.0
    for e in w.log:
        when = min(horizon, max(0.0, e['time'])); area += max(0.0, when - last) * n; last = when
        if e['event'] == 'birth': n += 1
        elif e['event'] == 'death': n -= 1
    area += max(0.0, horizon - last) * n
    L = dict(LEDGER)
    debits = L.get('S_metabolism', 0) + L.get('S_heat', 0) + L.get('S_furnace', 0)
    act_income = L.get('act_line', 0.0) + debits
    sinks = {k[2:]: -v if k not in ('S_metabolism', 'S_heat', 'S_furnace') else v for k, v in L.items() if k.startswith('S_')}
    out = {'agent_time': area, 'living': len(w.agents), 'fission_births': sum(1 for e in w.log if e['event'] == 'fission'),
           'births': sum(1 for e in w.log if e['event'] == 'birth'), 'deaths': L.get('D_deaths', 0), 'death_loss': L.get('D_death_loss', 0.0),
           'income_act_intake': act_income, 'income_forage': L.get('I_forage_intake', 0.0), 'income_fate': L.get('I_fate_reward', 0.0),
           'sinks': sinks, 'transfers': {k[2:]: v for k, v in L.items() if k.startswith('T_')},
           'mean_positive_energy': sum(max(0.0, a.energy) for a in w.agents.values()) / max(1, len(w.agents)), 'event_sha256': digest(w.log)}
    out['actions'] = L.get('act_lines', 0)
    out['net_sink_per_1000'] = 1000.0 * sum(sinks.values()) / area
    out['net_sink_per_1000_actions'] = 1000.0 * sum(sinks.values()) / max(1, out['actions'])
    out['sink_per_1000_actions'] = {k: 1000.0 * v / max(1, out['actions']) for k, v in sinks.items()}
    out['sink_per_1000'] = {k: 1000.0 * v / area for k, v in sinks.items()}
    return out
