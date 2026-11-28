#!/usr/bin/env python3
"""GOAL-RESPONSE-2 relay stage: the matched linguistic comparison, preserved from the first blind pilot. Python 3.8 compatible, standard library only.

For every case of every sealed block, three requests whose wording is identical across conditions and built only from a reader's choice:
  L   the choice of the Numogram-mediated reader on the live partner;
  Y   its choice on the yoked partner (another episode's zones);
  LO  the language-only arm: the choice of the reader that sees the partner's zones directly (what a language-only path could know).
At most 36 calls per block, in a precommitted order (sorted by a hash of the prompt, so the order carries no condition label), no retries, one worker, no schedule; the
first provider error stops the stage and the partial record is kept. The relay is a secondary renderer, not the source or the Numogram. The key is read from the environment
and is never printed. Scoring is the explicit choice letter against the revealed stance; the responses and masked pairs are saved for independent review of coherence,
informativeness and unsupported additions. Programmatic letter matching does not replace that review.

  python relay.py --selftest
  python relay.py --result RESULT_DIR --blocks block1 block2 block3 block4 --out OUT
"""
import argparse
import json
import lzma
import os
import random
import re
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib as G  # noqa: E402

MODEL = "claude-sonnet-5"   # the first dialogue assay's pinned model (P3.13 default)
MAX_TOKENS = 400
URL = "https://api.anthropic.com/v1/messages"
CAP_PER_BLOCK = 36


def call(prompt, key):
    body = G.canonical({"model": MODEL, "max_tokens": MAX_TOKENS, "stream": False, "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
    request = urllib.request.Request(URL, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as exc:
        return {"status": "provider_rejected", "http_status": int(exc.code), "text": ""}
    except (urllib.error.URLError, TimeoutError, OSError):
        return {"status": "transport_error", "http_status": None, "text": ""}
    try:
        data = json.loads(raw.decode("utf-8"))
        text = "".join(part.get("text", "") for part in data.get("content", []) if part.get("type") == "text")
    except Exception:
        return {"status": "invalid_provider_response", "http_status": status, "text": ""}
    return {"status": "ok" if text.strip() else "empty", "http_status": status, "text": text, "reported_model": data.get("model"),
            "stop_reason": data.get("stop_reason"), "raw_sha256": G.sha_text(raw.decode("utf-8", "replace"))}


def parse_choice(text):
    m = re.search(r"CHOICE:\s*([ABCD])", text or "")
    return "ABCD".index(m.group(1)) if m else None


def ordered(prompts, block):
    """A precommitted order that carries no condition label: sorted by a hash of the prompt and the block."""
    return sorted(prompts, key=lambda p: G.sha_text(p["prompt_sha256"] + "|" + block + "|" + p["case_id"] + "|" + p["condition"]))


def selftest():
    assert parse_choice("CHOICE: C\nTentatively, ...") == 2 and parse_choice("no choice here") is None
    ps = [{"case_id": "c%d" % i, "condition": c, "prompt_sha256": G.sha_text("%d%s" % (i, c))} for i in range(4) for c in ("L", "Y", "LO")]
    a, b = ordered(ps, "block1"), ordered(list(reversed(ps)), "block1")
    assert [x["case_id"] + x["condition"] for x in a] == [x["case_id"] + x["condition"] for x in b], "the order depends on the input order"
    assert len(a) == 12 and CAP_PER_BLOCK == 36
    print(G.canonical({"status": "PASS", "order_independent_of_input": True, "choice_parser": True, "cap_per_block": CAP_PER_BLOCK}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--result")
    ap.add_argument("--blocks", nargs="*", default=[])
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        print("RELAY_STATUS=" + G.canonical({"status": "no_credential"}))
        sys.exit(3)
    os.makedirs(a.out, exist_ok=True)
    records, stopped = [], None
    for block in a.blocks:
        prompts = json.load(open(os.path.join(a.result, block, "relay_prompts.json")))
        truth = {e["case_id"]: e for e in json.load(lzma.open(os.path.join(a.result, block, "episodes.json.xz"), "rt", encoding="utf-8"))}
        assert len(prompts) <= CAP_PER_BLOCK
        for p in ordered(prompts, block):
            rec = {"block": block, "case_id": p["case_id"], "condition": p["condition"], "prompt_sha256": p["prompt_sha256"], "order": p["order"], "suggestion": p["suggestion"]}
            result = call(p["prompt"], key)
            rec.update({k: v for k, v in result.items()})
            choice = parse_choice(result["text"])
            rec["choice_position"] = choice
            rec["choice_stance"] = None if choice is None else p["order"][choice]
            rec["truth_stance"] = truth[p["case_id"]]["stance_index"]
            rec["correct"] = None if choice is None else int(p["order"][choice] == truth[p["case_id"]]["stance_index"])
            records.append(rec)
            if result["status"] != "ok":
                stopped = {"block": block, "case_id": p["case_id"], "condition": p["condition"], "status": result["status"], "http_status": result.get("http_status")}
                break
        if stopped:
            break
    json.dump(records, open(os.path.join(a.out, "responses.json"), "w"), indent=1, sort_keys=True)
    by = {}
    for r in records:
        by.setdefault(r["condition"], []).append(r["correct"] if r["correct"] is not None else 0)
    scores = {"calls": len(records), "stopped": stopped, "accuracy_by_condition": {c: {"correct": sum(v), "n": len(v)} for c, v in by.items()}, "chance": 0.25, "model_requested": MODEL}
    json.dump(scores, open(os.path.join(a.out, "scores.json"), "w"), indent=1, sort_keys=True)
    # masked pairs for independent review: per case, the live and yoked responses in a random order with no condition label; the key is kept apart
    rng, sheet, key_rows = random.Random(20261128), [], []
    index = {}
    for r in records:
        index[(r["block"], r["case_id"], r["condition"])] = r
    for (block, case, cond), r in sorted(index.items()):
        if cond != "L" or (block, case, "Y") not in index:
            continue
        pair = [("A", index[(block, case, "L")]), ("B", index[(block, case, "Y")])]
        if rng.random() < 0.5:
            pair = [("A", index[(block, case, "Y")]), ("B", index[(block, case, "L")])]
        sheet.append("## %s %s\n" % (block, case) + "\n".join("**%s**\n%s\n" % (tag, x["text"].strip()) for tag, x in pair))
        key_rows.append({"block": block, "case_id": case, "A": pair[0][1]["condition"], "B": pair[1][1]["condition"]})
    open(os.path.join(a.out, "review_sheet_masked.md"), "w").write("\n".join(sheet))
    json.dump(key_rows, open(os.path.join(a.out, "review_key.json"), "w"), indent=1)
    print("RELAY_STATUS=" + G.canonical(scores))
    sys.exit(0 if not stopped else 4)


if __name__ == "__main__":
    main()
