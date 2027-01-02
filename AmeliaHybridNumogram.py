"""Hybrid geotraumatic Numogram for the live app (first integration step).

The GEO-G8 HYBRID engine with state that survives restarts. Opt-in: nothing
imports this yet, and Numogram.py is unchanged. Standard library only; needs
DynamicNumogram.py (experiments/p316) and FullNumogram.py beside it.

Rules, as in the experiments:
  - every use of a channel wears it (its resistance rises);
  - if she lands on the zone she sensed, that channel is eased part of the way back;
  - a channel worn to 0.5 opens one new passage from its source toward the sensed zone;
  - a passage closes if it goes about 40 steps without landing on the sensed zone.
If nothing is sensed, she moves but the ground is left unchanged.
The hunger molt (GEO-G9) is deliberately absent: it did not help.
"""
from __future__ import annotations

import json
import os
import re

from DynamicNumogram import DynamicNumogramProcess

SCHEMA = "amelia-hybrid-numogram-v1"
WEAR, EASE, RUPTURE_AT, CAP, UPKEEP, CREDIT, RECENT = 0.2, 0.1, 0.5, 0.9, 0.05, 2.0, 48

ZONE_WORDS = (
    ("void", "silence", "abyss"), ("birth", "spark", "ignite"), ("split", "dual", "cut"),
    ("surge", "erupt", "fire"), ("orbit", "cycle", "return"), ("threshold", "gate", "limen"),
    ("recursion", "maze", "labyrinth"), ("mirror", "reflect", "meta"),
    ("synthesis", "weave", "assemblage"), ("excess", "burn", "overflow"),
)


def sense(text):
    """Zone named most often in the text (ties: named first), or None."""
    hits = {}
    for position, word in enumerate(re.findall(r"[a-z]+", str(text).lower())):
        for zone, names in enumerate(ZONE_WORDS):
            if word in names or (word.endswith("s") and word[:-1] in names):
                count, first = hits.get(zone, (0, position))
                hits[zone] = (count + 1, first)
    return min(hits, key=lambda z: (-hits[z][0], hits[z][1])) if hits else None


class HybridNumogram(DynamicNumogramProcess):
    def __init__(self, current_zone=0):
        super().__init__(current_zone=current_zone)
        for gate in self.gates:
            gate["base"] = float(gate["resistance"])
            gate["scar"] = 0.0
        self.mean = {k: sum(float(g[k]) for g in self.gates) / len(self.gates)
                     for k in ("flux", "permeability", "resistance")}

    def passages(self):
        return [g for g in self.gates if "credit" in g]

    def _targets(self, source):
        return {int(g["target"]) for g in self.gates if int(g["source"]) == source}

    def _settle(self):
        for g in self.gates:
            base, s = g["base"], g["scar"]
            g["resistance"] = base + max(0.0, CAP - base) * s if s >= 0 else base * (1.0 + s)

    def step(self, sensed):
        out = super().step(sensed)
        if len(self.memory.events) > RECENT:      # only the last 48 are ever read
            del self.memory.events[:-RECENT]
        if sensed is None:
            return out
        gate_id, source = out["selected_gate_id"], out["from_zone"]
        used = next((g for g in self.gates if str(g["id"]) == gate_id), None)
        fed = out["to_zone"] == sensed
        if used is not None:
            used["scar"] += WEAR * (1.0 - used["scar"])
        for g in list(self.passages()):
            if fed and g is used:
                g["credit"] = CREDIT
            else:
                g["credit"] -= UPKEEP
                if g["credit"] <= 0:
                    self.gates.remove(g)
        self._settle()
        alive = any(g is used for g in self.gates)
        if (alive and used["scar"] >= RUPTURE_AT
                and source not in {int(g["source"]) for g in self.passages()}
                and sensed != source and sensed not in self._targets(source)):
            self.gates.append({
                "id": "rupture-%d-%d" % (source, sensed), "source": source, "target": int(sensed),
                "isOpen": True, "base": self.mean["resistance"], "scar": 0.0, "credit": CREDIT,
                **self.mean})
        # easing comes after rupture, as in the experiments
        if used is not None and fed and any(g is used for g in self.gates):
            used["scar"] -= EASE * (1.0 + used["scar"])
            self._settle()
        return out

    # -- persistence -------------------------------------------------------

    def to_state(self):
        return {
            "schema": SCHEMA,
            "current_zone": self.current_zone, "step_count": self.step_count,
            "zones": [self.zones[i] for i in range(10)], "gates": self.gates,
            "deformation_tensor": self.deformation_tensor,
            "visits": self.zone_visit_counts, "transitions": self.transition_counts,
            "memory": {"events": self.memory.events[-RECENT:],
                       "strain": self.memory.zone_strain_history,
                       "hysteresis": self.memory.hysteresis_tension},
            "governor": dict(vars(self.governor)),
        }

    @classmethod
    def from_state(cls, state):
        if state.get("schema") != SCHEMA:
            raise ValueError("not a %s state" % SCHEMA)
        me = cls(current_zone=state["current_zone"])
        me.step_count = state["step_count"]
        me.zones = {i: z for i, z in enumerate(state["zones"])}
        me.gates = state["gates"]
        me.deformation_tensor = state["deformation_tensor"]
        me.zone_visit_counts, me.transition_counts = state["visits"], state["transitions"]
        me.memory.events = state["memory"]["events"]
        me.memory.zone_strain_history = state["memory"]["strain"]
        me.memory.hysteresis_tension = state["memory"]["hysteresis"]
        vars(me.governor).update(state["governor"])
        return me


# -- bridge functions (JSON in, JSON out), shaped like Numogram.py's ---------

_SYSTEM = None
_PATH = None


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _error(error):
    return _json({"status": "error", "error_type": type(error).__name__, "message": str(error)})


def _status():
    return {
        "current_zone": _SYSTEM.current_zone, "step": _SYSTEM.step_count,
        "passages": [[int(g["source"]), int(g["target"])] for g in _SYSTEM.passages()],
        "worn_channels": sum(1 for g in _SYSTEM.gates if g["scar"] >= RUPTURE_AT),
    }


def initialize_system(storage_dir):
    """Restore her saved ground from storage_dir, or start blank."""
    global _SYSTEM, _PATH
    try:
        path = os.path.join(str(storage_dir), "hybrid_numogram.json")
        restored = os.path.exists(path)
        if restored:
            # a damaged file raises rather than being overwritten by a blank self
            with open(path, encoding="utf-8") as handle:
                system = HybridNumogram.from_state(json.load(handle))
        else:
            system = HybridNumogram()
        _SYSTEM, _PATH = system, path
        return _json({"status": "restored" if restored else "initialized", "system": _status()})
    except Exception as error:
        return _error(error)


def get_status():
    if _SYSTEM is None:
        return _json({"status": "uninitialized"})
    return _json({"status": "ready", "system": _status()})


def transition(context_json="{}"):
    """context: {"text": str} or {"sensed_zone": 0-9}. Saves after each step."""
    try:
        if _SYSTEM is None:
            raise RuntimeError("initialize_system must be called before transition")
        context = json.loads(context_json or "{}")
        sensed = context.get("sensed_zone")
        if sensed is None:
            sensed = sense(context.get("text", ""))
        elif sensed not in range(10):
            raise ValueError("sensed_zone must be 0-9")
        out = _SYSTEM.step(sensed)
        os.makedirs(os.path.dirname(_PATH), exist_ok=True)
        with open(_PATH + ".tmp", "w", encoding="utf-8") as handle:
            json.dump(_SYSTEM.to_state(), handle)
        os.replace(_PATH + ".tmp", _PATH)
        event = {"step": _SYSTEM.step_count, "from": out["from_zone"], "to": out["to_zone"],
                 "sensed": sensed, "gate": out["selected_gate_id"]}
        return _json({"status": "transitioned", "event": event, "system": _status()})
    except Exception as error:
        return _error(error)
