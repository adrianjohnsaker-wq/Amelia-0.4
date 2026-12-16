"""Pilot harness: the CyberGothic digit-string engine with two controlled knobs.

S (solar influx) scales the per-action intake cap and the per-action renewal cap of the zone pools
    (native: intake 0.34, renewal 0.30, so S = 1 is the native engine).
g (feedback gain) is the heat -> clock coupling in `rate` (native: 0.15, so g = 0.15 is the native engine).
Everything else is the archived engine, unchanged.  With S=1, g=0.15 the event log is byte-identical to the archived World.
"""
import os, sys, heapq, math, random, hashlib, json
from collections import Counter
ENG = os.environ.get('CG_ENGINE_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine')
sys.path.insert(0, ENG)
os.environ['CG_TOPOLOGY'] = 'canonical'
import legacy_engine as LE
import topology as T
sys.path.insert(0, os.path.dirname(__file__))
Config, Entropy = LE.Config, LE.Entropy


class SolarWorld(LE.World):
    def __init__(self, config, entropy, S=1.0, g=0.15, graph=None, record=True, **kw):
        self.S, self.g, self.record = S, g, record
        self.intake_total = 0.0
        self.heat_gen = 0.0
        self.tokens = []        # (time, opcode) of every executed instruction
        self.births = []        # (time, ident, genome)
        self.cnt = Counter()
        super().__init__(config, entropy, **kw)
        if graph is not None:
            self.graph = {z: tuple(sorted(graph[z])) for z in range(10)}

    # ---- lean event logging (no RNG involved in emit) ----
    def emit(self, event, **d):
        self.cnt[event] += 1
        if not self.record:
            return
        if event == 'execute':
            self.tokens.append((self.now, d['opcode']))
        elif event == 'birth':
            self.births.append((self.now, d['agent'], d['genome']))
        elif event == 'genome_mutation':
            self.births.append((self.now, d['agent'], d['after']))

    def rate(self, agent):
        if not self.cfg.local_clocks:
            return 1.0
        base = 2.8 if agent.zone in T.FURNACE else (0.8 if agent.zone in T.SLOW else 1.0)
        congestion = 1 + 0.10 * len(self.occupants(agent.zone))
        return min(8.0, base * (1 + self.g * agent.heat) / congestion)

    def act(self, agent):
        # identical to LE.World.act except the two S factors on intake and renewal
        self.actions += 1
        z = agent.zone
        self.zone_actions[z] += 1
        agent.age += 1
        if z in T.RECYCLE_ZONES and self.waiting_corpses:
            cid = min(self.waiting_corpses)
            self.waiting_corpses.remove(cid)
            if cid in self.corpses:
                self.enqueue(self.now + 1.5, "ferment", cid)
        twin = 9 - z
        transfer = min(0.08, self.resources[twin])
        self.resources[twin] -= transfer
        self.resources[z] += transfer
        intake = min(0.34 * self.S, self.resources[z])
        self.resources[z] -= intake
        renewal = min(0.30 * self.S, 8.0 - self.resources[z])
        self.resources[z] += renewal
        self.intake_total += intake
        agent.energy += intake - 0.24 - (0.04 if z in T.FURNACE else 0.0) - 0.012 * agent.heat
        agent.heat = max(0.0, agent.heat - (0.08 if z in T.FURNACE else 0.22))
        before_genome, before_ip = agent.genome, agent.ip
        operand = int(agent.genome[agent.ip])
        address = LE.matrix_address(z, operand)
        op = self.matrix[address]
        self.emit("execute", agent=agent.ident, zone=z, ip=before_ip, genome=before_genome, operand=operand,
                  address=f"{address:02d}", opcode=op, energy=round(agent.energy, 6), heat=round(agent.heat, 6),
                  twin=twin, twin_transfer=round(transfer, 6), intake=round(intake, 6),
                  renewal=round(renewal, 6), zone_resource=round(self.resources[z], 6),
                  twin_resource=round(self.resources[twin], 6))
        h0 = agent.heat
        self.execute(agent, op, operand)
        self.heat_gen += max(0.0, agent.heat - h0)
        if agent.ident not in self.agents:
            return
        agent.ip = (agent.ip + 1) % len(agent.genome)
        peers = self.occupants(z, agent.ident)
        if peers and self.rng.random() < 0.6:
            self.infect(agent, self.rng.choice(peers))
        if self.rng.random() < (0.12 if z in T.FURNACE else 0.035):
            self.mutate_genome(agent, "furnace" if z in T.FURNACE else "background")
        if self.rng.random() < self.cfg.opcode_mutation_probability:
            self.mutate_matrix()
        if z in T.RECYCLE_ZONES and agent.energy > 7.2 and self.rng.random() < 0.15:
            self.fission(agent)
        if self.cfg.meltdown and agent.heat >= 5:
            self.emit("meltdown", agent=agent.ident, zone=z, heat=round(agent.heat, 6))
            fragment_len = max(1, len(agent.genome) // 2)
            self.corpse(z, agent.genome[:fragment_len], agent.ident, "shrapnel")
            self.kill(agent, "meltdown")
        elif agent.energy <= 0 or agent.age >= 120:
            self.kill(agent, "starvation" if agent.energy <= 0 else "senescence")
        else:
            dwell = self.warp_dwell.get(agent.ident, 0)
            if self.rng.random() < 0.62:
                local = {t for s, t in self.flight_gates[agent.ident] if s == z}
                exits = tuple(sorted(set(self.graph[z]) | local)) if local else self.graph[z]
                weights = [(1 + 0.2 * (9 - to if self.inverted_until[z] > self.now else to)) for to in exits]
                to = self.rng.choices(exits, weights=weights, k=1)[0]
                agent.zone = to
                self.transitions[f"{z}->{to}"] += 1
                self.emit("move", agent=agent.ident, source=z, target=to)
            self.warp_dwell[agent.ident] = dwell + 1 if agent.zone in (3, 6) else 0
            agent.history.append((agent.genome, agent.ip))
            agent.history = agent.history[-8:]
            self.schedule_agent(agent)
        self.resolve_forecasts(z)
        if agent.ident in self.agents and agent.zone != z:
            self.resolve_forecasts(agent.zone)
        self.emit("action_end", agent=agent.ident, alive=agent.ident in self.agents)

    def advance(self, until):
        if not self.started:
            self.started = True
            for a in self.agents.values():
                self.schedule_agent(a)
        while self.queue and self.agents and self.queue[0][0] <= until and self.actions < self.cfg.actions:
            when, _, kind, ident, token = heapq.heappop(self.queue)
            if kind == "agent":
                a = self.agents.get(ident)
                if a is None or token != a.token:
                    continue
                self.now = when
                self.act(a)
            elif kind == "ferment":
                if ident in self.corpses:
                    self.now = when
                    self.ferment(ident)
            elif kind == "forecast":
                if ident in self.forecasts:
                    self.now = when
                    self.expire_forecast(ident)
        return self
