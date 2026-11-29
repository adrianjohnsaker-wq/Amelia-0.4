"""Verify saved local event chain, commitments and prediction ordering."""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def audit(folder):
    folder = Path(folder)
    previous = "0" * 64
    per_case = defaultdict(list)
    counters = Counter()
    freeze_seq = None
    for seq, line in enumerate((folder / "journal.jsonl").read_text().splitlines(), 1):
        item = json.loads(line)
        expected_hash = item.pop("hash")
        if item["seq"] != seq or item["previous"] != previous or sha(item) != expected_hash:
            raise ValueError("journal hash or sequence mismatch")
        previous = expected_hash
        counters[item["kind"]] += 1
        if item["kind"] == "run_manifest":
            if hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest() != item["data"]["sha256"]:
                raise ValueError("run manifest hash mismatch")
        if item["kind"] == "readers_frozen":
            if freeze_seq is not None:
                raise ValueError("multiple reader freezes")
            freeze_seq = seq
            if hashlib.sha256((folder / "fitted_readers.json").read_bytes()).hexdigest() != item["data"]["fitted_sha256"]:
                raise ValueError("fitted reader hash mismatch")
        if item["case_id"] is not None:
            per_case[item["case_id"]].append(item)
    verified = 0
    for case_id, events in per_case.items():
        kinds = [e["kind"] for e in events]
        if "outcome_and_reveal" not in kinds:
            continue
        required = ["attempt", "source_commitment", "matched_initial_state"] + ["interaction"] * 6 + ["eligibility_screen"] + [
            "prediction_lock", "source_request_intent", "source_responses", "source_reveal", "outcome_and_reveal"]
        if kinds != required:
            raise ValueError("invalid event order: " + case_id)
        if case_id.startswith("evaluation-") and (freeze_seq is None or events[0]["seq"] <= freeze_seq):
            raise ValueError("evaluation began before calibration was frozen")
        commitment = events[1]["data"]["commitment"]
        matched = events[2]["data"]
        if sha(matched["state"]) != matched["active_sha256"] or matched["active_sha256"] != matched["shadow_sha256"]:
            raise ValueError("initial shadow state mismatch: " + case_id)
        lock, intent, response, reveal, outcome = [e["data"] for e in events[-5:]]
        if reveal["reveal"] != outcome["reveal"]:
            raise ValueError("saved source reveal changed: " + case_id)
        if sha(outcome["reveal"]) != commitment or outcome["reveal"]["case_id"] != case_id:
            raise ValueError("source commitment mismatch: " + case_id)
        if sha(lock["payload"]) != lock["sha256"] or intent["lock_sha256"] != lock["sha256"] or response["lock_sha256"] != lock["sha256"]:
            raise ValueError("prediction lock mismatch: " + case_id)
        history = [e["data"]["history"] for e in events if e["kind"] == "interaction"]
        for event in (e for e in events if e["kind"] == "interaction"):
            active = event["data"]["active"]
            offered = [d for d in active["transition"]["decisions"] if d["eventId"] == active["event_id"]]
            if len(offered) != 1 or not offered[0]["applied"] or offered[0]["disposition"] != "ATTEND":
                raise ValueError("the recorded source encounter was not admitted: " + case_id)
        if sha(history) != lock["payload"]["history_sha256"]:
            raise ValueError("history mismatch: " + case_id)
        if response["primary"]["response"] != outcome["truth_response"] or response["alternative"]["response"] != outcome["alt_response"]:
            raise ValueError("source response mismatch: " + case_id)
        if "goal_index" in canonical(history) or '"salt"' in canonical(history):
            raise ValueError("private source fields found in reader history")
        forecasts = lock["payload"]["forecasts"]
        if case_id.startswith("evaluation-"):
            if set(forecasts) != {"amelia_numogram", "matched_linguistic", "history_maze", "intervention_only"}:
                raise ValueError("missing comparison arm")
            for f in forecasts.values():
                for key in ("goal_probabilities", "response_probabilities", "alternative_response_probabilities"):
                    if abs(sum(f[key].values()) - 1.0) > 1e-7:
                        raise ValueError("forecast is not a probability distribution")
        verified += 1
    return {"status": "PASS", "events": sum(counters.values()), "complete_cases_checked": verified,
            "incomplete_attempts": counters["incomplete"], "journal_head_sha256": previous,
            "limitation": "Local record integrity and ordering only; not an independent timestamp or OS-isolation proof."}


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1]), indent=2, sort_keys=True))
