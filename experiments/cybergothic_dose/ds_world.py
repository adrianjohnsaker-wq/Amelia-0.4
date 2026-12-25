"""BASE-3 harness (development draft): is it the dispersal or the extra energy that does the work in BASE-2's heat-wide arm?
Same ecology as BASE-1/2 (INTRON-SEL-1 bare).  The natural engine routes 35% of a melting host's energy to a vault, released into the Plex's resource pool (capped at 8).  In every arm but natural and heatnone that route is off and the share of the melting host's energy given up, `f` x 35%... is handed straight to living hosts:
  natural    the engine's vault route (dose about 47 units a world released)
  heatnone   no return (BASE-1, BASE-2)
  wide50     half the share (17.5%) shared equally among ALL other living agents in every zone (dose about natural's)
  wide100    the whole share (35%) shared equally among all other living agents (BASE-2's heat-wide; dose about 90 to 100)
  wide200    twice the share (70%, capped at the host's energy) shared equally among all others
  local100   the whole share shared equally among the other agents in the melting host's own zone; if it has none, to one random other agent (same dose, no plane)
  one100     the whole share to ONE random other living agent (same dose, no dispersal)
The random choice in one100 and local100 uses a separate generator seeded from the seed, so the engine's random stream is not touched by the choice itself.
Outcomes as BASE-2 (including energy flows and the energy and heat held by hosts)."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cybergothic_cycle'))
import cy_world as C
ARMS = ('natural', 'heatnone', 'wide50', 'wide100', 'wide200', 'local100', 'one100')
SHARE = {'wide50': .175, 'wide100': .35, 'wide200': .70, 'local100': .35, 'one100': .35}


def build(seed, arm):
    w = C.B.build(seed, 'natural')
    if arm == 'heatnone': w.salvage_feedback = False
    if arm in SHARE:
        w.salvage_feedback = False
        rg = random.Random(seed * 7919 + 13); okill = w.kill; share = SHARE[arm]
        def kill(agent, cause):
            if cause == 'meltdown' and agent.ident in w.agents:
                others = [a for a in w.agents.values() if a.ident != agent.ident]
                amount = min(max(0.0, agent.energy), max(0.0, agent.energy) * share) if others else 0.0
                if amount > 0:
                    if arm.startswith('wide'): rec = others
                    elif arm == 'one100': rec = [rg.choice(sorted(others, key=lambda a: a.ident))]
                    else:
                        rec = [a for a in others if a.zone == agent.zone] or [rg.choice(sorted(others, key=lambda a: a.ident))]
                    agent.energy -= amount
                    for a in rec: a.energy += amount / len(rec)
                    w.emit("heat_dispersal", agent=agent.ident, zone=agent.zone, energy=round(amount, 9), recipients=len(rec))
            return okill(agent, cause)
        w.kill = kill
    return w


def run_arm(seed, arm):
    C.build = build
    return C.run_arm(seed, arm)


def run_seed(seed, arms=ARMS):
    return {'seed': seed, 'arms': {a: run_arm(seed, a) for a in arms}}
