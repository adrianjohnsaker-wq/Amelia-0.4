"""Mutation wing (exploratory): SolarWorld plus a surplus-to-mutation coupling.

M is the mutation gain.  After each action both the genome-mutation probability (native 0.12 furnace / 0.035 elsewhere) and
the opcode-matrix mutation probability (native 0.025) are multiplied by f = base + M * s (base = 1 keeps the native rate; base = 0 makes all mutation surplus-driven), where s = max(0, energy - 4) / 4 is the
agent's energy above the fission gate in units of the gate.  M = 0 draws the same random numbers as the native engine and
reproduces it exactly (regress_mut.py).  S and the native g are inherited from the frozen SOLAR-1 harness, which is imported unchanged.
"""
import os, sys, heapq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from solar_world import SolarWorld, Config, Entropy, LE, T   # frozen harness, unchanged
import graph_control as GC


class MutWorld(SolarWorld):
    def __init__(self, config, entropy, S=1.0, g=0.15, M=0.0, base=1.0, **kw):
        self.M, self.base = M, base
        super().__init__(config, entropy, S=S, g=g, **kw)

    def act(self, agent):
        # SolarWorld.act with the surplus-to-mutation factor f (the only difference)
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
        # surplus s: energy above the fission gate (4.0), in units of the gate; M = 0 is the native engine
        f = self.base + self.M * max(0.0, agent.energy - 4.0) / 4.0
        if self.rng.random() < min(1.0, (0.12 if z in T.FURNACE else 0.035) * f):
            self.mutate_genome(agent, "furnace" if z in T.FURNACE else "background")
        if self.rng.random() < min(1.0, self.cfg.opcode_mutation_probability * f):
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

