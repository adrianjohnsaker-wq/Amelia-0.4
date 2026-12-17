"""Long-loop wing (exploratory): SolarWorld with endogenous capture and wiring.

Land's positive feedback is a long-range recursion in which surplus is reinvested into new energy capture and new wiring.  Here, after each action, a host
with energy above the fission gate (4.0) pays an investment  inv = RHO * (energy - 4)  out of its own energy (so the loop is paid for, not free), and
  capture:  the zone's capture multiplier Sz[z] rises by  LAM * inv * (1 - Sz[z] / S_MAX)          (Sz starts at S0 in every zone; S_MAX = 3.0)
  wiring:   with probability  min(1, WIRE * inv)  a new gate z -> w is added to the graph, w drawn uniformly from the zones not already reachable from z.
Sz multiplies the per-action intake and renewal caps of zone z (as S does in SolarWorld).  RHO = 0 draws the same random numbers as SolarWorld and reproduces it
exactly (regress_loop.py); the RNG for the wiring draw is a separate stream, so enabling wiring does not disturb the engine's own random stream.
"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_solar'))
from solar_world import SolarWorld, Config, Entropy, LE, T
import graph_control as GC

S_MAX = 3.0


class LoopWorld(SolarWorld):
    def __init__(self, config, entropy, S=1.0, g=0.15, RHO=0.0, LAM=0.0, WIRE=0.0, schedule=None, **kw):
        self.RHO, self.LAM, self.WIRE = RHO, LAM, WIRE
        self.schedule = schedule      # replay control: per-zone list of capture multipliers at t = 0, 1, 2, ... (linear interpolation); capture is then exogenous
        self.Sz = [S] * 10
        self.wire_rng = random.Random(('wire', config.seed).__repr__())
        self.gates_added = 0
        self.invested = 0.0
        super().__init__(config, entropy, S=S, g=g, **kw)
        self.graph = {z: tuple(v) for z, v in self.graph.items()}   # private copy: wiring must never leak across worlds

    def sched_at(self, z):
        v = self.schedule[z]
        k = int(self.now)
        if k >= len(v) - 1:
            return v[-1]
        f = self.now - k
        return v[k] + f * (v[k + 1] - v[k])

    def act(self, agent):
        # SolarWorld.act with S -> Sz[z] in intake and renewal, plus the investment step after the engine's own mutation draws
        self.actions += 1
        z = agent.zone
        if self.schedule is not None:
            self.Sz[z] = self.sched_at(z)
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
        intake = min(0.34 * self.Sz[z], self.resources[z])
        self.resources[z] -= intake
        renewal = min(0.30 * self.Sz[z], 8.0 - self.resources[z])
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
        # ---- the long loop: pay out of surplus, raise capture and/or add a gate (inert when RHO = 0) ----
        if self.RHO > 0 and agent.ident in self.agents and agent.energy > 4.0:
            inv = self.RHO * (agent.energy - 4.0)
            agent.energy -= inv
            self.invested += inv
            if self.LAM > 0 and self.schedule is None:
                self.Sz[z] += self.LAM * inv * (1.0 - self.Sz[z] / S_MAX)
            if self.WIRE > 0 and self.wire_rng.random() < min(1.0, self.WIRE * inv):
                cand = [w for w in range(10) if w != z and w not in self.graph[z]]
                if cand:
                    w = self.wire_rng.choice(cand)
                    self.graph[z] = tuple(sorted(set(self.graph[z]) | {w}))
                    self.gates_added += 1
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
