"""SOLAR-2 harness: the paper's own ecology (the Reactor layer: line of flight, catastrophe, archive, canonical Numogram)
with two controlled knobs.

S (solar influx) multiplies the per-action intake cap (native 0.34), the per-action renewal cap (native 0.30) and the reactor pulse renewal (native 0.18).
g (clock gain) is the heat -> clock coupling in `rate` (native 0.15).  `feedback_gain` is the Reactor's own catastrophe multiplier (native 1.35) and is a separate knob.
Everything else is the archived engine (engine/legacy_engine.py, topology.py, reactor.py, unchanged).  `act` below is LE.World.act transcribed with
the S factors on intake and renewal; the line-of-flight branch is kept.  With S = 1, g = 0.15 the dynamics are identical to Reactor (regress2.py).
Reconstitution from the archive is OFF so that extinction is absorbing (disclosed in REGISTRATION.md).
"""
import os, sys, heapq
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.environ.get('CG_ENGINE_DIR') or os.path.join(HERE, 'engine')
sys.path.insert(0, ENG)
os.environ['CG_TOPOLOGY'] = 'canonical'
import legacy_engine as LE
import topology as T
from legacy_engine import matrix_address
from reactor import Reactor
Config, Entropy = LE.Config, LE.Entropy


class FullSolarWorld(Reactor):
    def __init__(self, config, entropy, S=1.0, g=0.15, graph=None, record=False, feedback_gain=None, reconstitution=False, **kw):
        self.S, self.g, self.record = S, g, record
        self.cnt = Counter()
        super().__init__(config, entropy, **kw)
        self.pulse_renewal = 0.18 * S
        self.reconstitution = reconstitution
        if feedback_gain is not None:
            self.feedback_gain = feedback_gain
        if graph is not None:
            self.graph = {z: tuple(sorted(graph[z])) for z in range(10)}

    def emit(self, event, **d):          # lean counters; draws no random numbers
        self.cnt[event] += 1

    def rate(self, agent):
        if not self.cfg.local_clocks:
            return 1.0
        base = 2.8 if agent.zone in T.FURNACE else (0.8 if agent.zone in T.SLOW else 1.0)
        congestion = 1 + 0.10 * len(self.occupants(agent.zone))
        return min(8.0, base * (1 + self.g * agent.heat) / congestion)

    def act(self, agent):
        self.actions += 1
        z = agent.zone
        self.zone_actions[z] += 1
        agent.age += 1
        if z in T.RECYCLE_ZONES and self.waiting_corpses:
            corpse_id = min(self.waiting_corpses)
            self.waiting_corpses.remove(corpse_id)
            if corpse_id in self.corpses:
                self.enqueue(self.now + 1.5, "ferment", corpse_id)
        # Intake is drawn from a finite local pool; a small transfer from the twin
        # gives the ecological syzygy its explicit antagonism. Renewal is an input.
        twin = 9 - z
        transfer = min(0.08, self.resources[twin])
        self.resources[twin] -= transfer
        self.resources[z] += transfer
        intake = min(0.34 * self.S, self.resources[z])
        self.resources[z] -= intake
        renewal = min(0.30 * self.S, 8.0 - self.resources[z])
        self.resources[z] += renewal
        agent.energy += intake - 0.24 - (0.04 if z in T.FURNACE else 0.0) - 0.012 * agent.heat
        agent.heat = max(0.0, agent.heat - (0.08 if z in T.FURNACE else 0.22))

        before_genome = agent.genome
        before_ip = agent.ip
        operand = int(agent.genome[agent.ip])
        address = matrix_address(z, operand)
        op = self.matrix[address]
        self.emit("execute", agent=agent.ident, zone=z, ip=before_ip,
                  genome=before_genome, operand=operand, address=f"{address:02d}", opcode=op,
                  energy=round(agent.energy, 6), heat=round(agent.heat, 6),
                  twin=twin, twin_transfer=round(transfer, 6), intake=round(intake, 6),
                  renewal=round(renewal, 6), zone_resource=round(self.resources[z], 6),
                  twin_resource=round(self.resources[twin], 6))
        self.execute(agent, op, operand)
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
            releasing = self.flight_mode != "off" and z in (3, 6) and dwell >= self.flight_theta
            if releasing:
                # No ND-1 activation or named input exists in this ecology.
                # Resource pools are an explicitly experimental local proxy;
                # low zone number wins exact ties, as in the native loop.
                allowed = (0, 1, 2, 4, 7, 8, 9)
                to = max(allowed, key=lambda c: (self.resources[c], -c))
                if self.flight_mode == "persistent":
                    edge = (z, to)
                    local_gates = self.flight_gates[agent.ident]
                    if edge not in local_gates and to not in self.graph[z]:
                        local_gates.add(edge)
                        self.emit("warp_born_gate", agent=agent.ident, source=z, target=to)
                self.emit("flight", agent=agent.ident, source=z, target=to,
                          mode=self.flight_mode, threshold=self.flight_theta,
                          dwell_before=dwell, selector="resource_proxy",
                          candidates={str(c): round(self.resources[c], 6) for c in allowed})
                agent.zone = to
                self.transitions[f"{z}->{to}"] += 1
                self.emit("move", agent=agent.ident, source=z, target=to, via="flight")
            elif self.rng.random() < 0.62:
                local = {target for source, target in self.flight_gates[agent.ident] if source == z}
                exits = tuple(sorted(set(self.graph[z]) | local)) if local else self.graph[z]
                # The uniform control removes the zone-number preference.
                weights = ([1.0] * len(exits) if self.weight_mode == "uniform" else
                           [(1 + 0.2 * (9 - to if self.inverted_until[z] > self.now else to))
                            for to in exits])
                to = self.rng.choices(exits, weights=weights, k=1)[0]
                agent.zone = to
                self.transitions[f"{z}->{to}"] += 1
                if to not in self.graph[z]:
                    self.emit("move", agent=agent.ident, source=z, target=to, via="warp_born_gate")
                else:
                    self.emit("move", agent=agent.ident, source=z, target=to)
            self.warp_dwell[agent.ident] = dwell + 1 if agent.zone in (3, 6) else 0
            agent.history.append((agent.genome, agent.ip))
            agent.history = agent.history[-8:]
            self.schedule_agent(agent)
        self.resolve_forecasts(z)
        if agent.ident in self.agents and agent.zone != z:
            self.resolve_forecasts(agent.zone)
        # An audit boundary only; no state, scheduling or random draw changes.
        self.emit("action_end", agent=agent.ident, alive=agent.ident in self.agents)

    def advance(self, until):
        super().advance(until_time=until)
        return self
