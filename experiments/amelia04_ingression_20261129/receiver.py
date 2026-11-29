"""Experimental, auditable Outside-encounter adapter for the Amelia 0.4 port.

The substrate, trait, governor and native PFM equations are copied from the
unmodified P3.16 port. The extra input-channel rules are a Python adaptation
of the archived OutsideEncounterRuntime (fixed-0.72 admission rule). This file
is an experiment, not the deployed app and not a claim of byte-level parity.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "experiments" / "p316"))
from DynamicNumogram import DynamicNumogramProcess, IntegratedMemorySystem, evolve_trait_step


class EncounterMemory(IntegratedMemorySystem):
    def read_memory_bias(self):
        # Add the archived Outside receiver's attention memory (last 48 events).
        # Compute before rounding, as in OutsideEncounterMemory.
        base = [0.0] * 10
        max_strain, dominant, coherence = -1.0, 0, 0.0
        recent = self.events[-48:]
        for ev in recent:
            base[int(ev["targetZone"])] += float(ev["fluxDelta"]) * float(ev["phaseCoherence"]) * 0.12
            for decision in ev.get("encounters", []):
                if decision["disposition"] == "ATTEND" and decision["applied"]:
                    for z, weight in enumerate(decision["attentionVector"]):
                        base[z] += float(weight) * 0.045
            coherence += float(ev["phaseCoherence"])
        for z in range(10):
            base[z] = round(base[z] + self.zone_strain_history[z] * 0.08, 4)
            if self.zone_strain_history[z] > max_strain:
                dominant, max_strain = z, self.zone_strain_history[z]
        from DynamicNumogram import MemoryReadout
        return MemoryReadout(base, round(self.hysteresis_tension, 4), dominant,
                             len(self.events), round(coherence / len(recent) if recent else 0.95, 4))


class EncounterProcess(DynamicNumogramProcess):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.memory = EncounterMemory()
        self.queue = []

    def _decide(self, event):
        vec = event.get("attentionVector")
        valid = (isinstance(vec, list) and len(vec) == 10 and
                 all(isinstance(x, (int, float)) and math.isfinite(x) and 0 <= x <= 1 for x in vec) and
                 0.99 < sum(vec) < 1.01 and bool(event.get("eventId")) and
                 len(event.get("sourceDigest", "")) == 64)
        if not valid:
            return "REFUSE", "invalid encounter"
        tel = self.governor.telemetry()
        if tel["governorStatus"] == "LOCKED_RECOVERY" or tel["antiLockIntegrity"] < 85:
            return "DEFER", "locked recovery"
        if tel["deformationFieldTension"] >= 0.72:
            return "DEFER", "tension >= 0.72"
        return "ATTEND", "admitted"

    def _gate(self, offered):
        decisions, attended = [], None
        if self.queue:
            first = self.queue[0]
            disposition, reason = self._decide(first)
            if disposition == "ATTEND":
                attended = self.queue.pop(0)
            decisions.append({**first, "disposition": disposition, "reason": reason,
                              "applied": disposition == "ATTEND", "wasQueued": True})
        if offered is not None:
            disposition, reason = self._decide(offered)
            if disposition == "ATTEND" and attended is not None:
                disposition, reason = "DEFER", "older encounter admitted"
            if disposition == "ATTEND":
                attended = offered
            elif disposition == "DEFER":
                if len(self.queue) < 32:
                    self.queue.append(offered)
                else:
                    disposition, reason = "REFUSE", "queue full"
            decisions.append({**offered, "disposition": disposition, "reason": reason,
                              "applied": disposition == "ATTEND", "wasQueued": False})
        return attended, decisions

    def step(self, input_zone: Optional[int] = None, encounter=None, gain=0.9):
        # This sequence follows the P3.16 method: memory -> trait -> governor ->
        # gate scoring -> PFM -> tensor. Encounter logic is the added adapter.
        self.step_count += 1
        gov_before = self.governor.telemetry()
        mem_readout = self.memory.read_memory_bias()
        effective_bias = list(mem_readout.bias_vector) if self.pfm_feedback else [0.0] * 10
        self.last_trait_snapshot = evolve_trait_step(
            self.zones, self.gates, float(gov_before["momentumDampingFactor"]),
            float(gov_before["advisoryWeight"]), effective_bias, False)
        self.last_audit = self.governor.audit(self.zones, mem_readout.hysteresis_tension, False)
        attended, decisions = self._gate(encounter)
        source = self.current_zone
        options = [g for g in self.gates if bool(g["isOpen"]) and int(g["source"]) == source]
        target, best, best_gate, scores = source, -float("inf"), None, []
        for gate in options:
            candidate = int(gate["target"])
            z = self.zones[candidate]
            native = (float(gate["flux"]) * (1.0 - float(gate["resistance"]))
                      + effective_bias[candidate] * 0.4 + float(z["activation"]) * 0.2
                      + math.cos(float(z["phaseAngle"])) * 0.1
                      + (0.35 if input_zone is not None and candidate == int(input_zone) else 0.0))
            attention = gain * float(attended["attentionVector"][candidate]) if attended else 0.0
            score = native + attention
            scores.append({"gate": str(gate["id"]), "target": candidate,
                           "native": native, "attention": attention, "score": score})
            if score > best:
                best, target, best_gate = score, candidate, gate
        tz, sz = self.zones[target], self.zones[source]
        flux_delta = round(max(0.005, min(0.18, abs(float(tz["activation"]) - float(sz["activation"])) * 0.12 + 0.025)), 6)
        phase_coherence = round(max(0.05, min(1.0, (1.0 + math.cos(float(tz["phaseAngle"]) - float(sz["phaseAngle"]))) / 2.0)), 6)
        self.memory.append({"blockIndex": self.step_count, "depth": self.step_count,
            "targetZone": target, "fluxDelta": flux_delta, "phaseCoherence": phase_coherence,
            "strainRelaxation": 0.025,
            "eventDigest": "p316:{}:{}:{}:{}".format(self.step_count, source, target, input_zone),
            "timestamp": self.step_count, "kind": "STEP", "fromZone": source,
            "inputZone": input_zone, "encounters": decisions})
        self.current_zone = target
        self.zone_visit_counts[target] += 1
        self.transition_counts[source][target] += 1
        for i in range(10):
            self.deformation_tensor[i] = (self.deformation_tensor[i] * 0.95
                + (float(self.zones[i]["deformationStress"]) + effective_bias[i]) * 0.05)
        return {"from_zone": source, "to_zone": target,
                "selected_gate_id": None if best_gate is None else str(best_gate["id"]),
                "selected_phase_angle": float(self.zones[target]["phaseAngle"]),
                "flux_delta": flux_delta, "phase_coherence": phase_coherence,
                "memory_bias": effective_bias, "memory_hysteresis": mem_readout.hysteresis_tension,
                "dominant_deformed_zone": mem_readout.dominant_deformed_zone,
                "governor": self.last_audit["telemetry"], "trait": self.last_trait_snapshot,
                "decisions": decisions, "gate_scores": scores, "queue_length": len(self.queue)}

