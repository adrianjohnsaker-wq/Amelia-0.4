"""FLOW-1 stage 0: tests of the development probe's decisions, each on a case whose answer is known. DEVELOPMENT ONLY.

The probe's three selection steps (SR-1) are pure functions of stored evidence, so they can be tested without running a model. The
supply case that exposed a tie decided by rounding error in the first selection run is kept here as a regression test.

Run from this directory:   python3 -m pytest -q -p no:cacheprovider test_flow1_probe.py
"""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import flow1_probe as fp                      # noqa: E402

# the shares of the first selection run (60 selection seeds, geo 0.6, cascade 0.1): 0.70 and 0.60 are both 0.05 from the target 0.65
FIRST_RUN_SUPPLY = {
    "n_in=2 ambient=4": 0.0, "n_in=2 ambient=8": 0.0, "n_in=2 ambient=12": 0.016666666666666666, "n_in=2 ambient=16": 0.7,
    "n_in=3 ambient=4": 0.0, "n_in=3 ambient=8": 0.16666666666666666, "n_in=3 ambient=12": 0.6, "n_in=3 ambient=16": 0.9666666666666667,
    "n_in=4 ambient=4": 0.4166666666666667, "n_in=4 ambient=8": 0.8166666666666667, "n_in=4 ambient=12": 0.95, "n_in=4 ambient=16": 0.9833333333333333,
}


def test_geo_is_the_smallest_value_of_the_grid_that_reaches_the_minimum():
    assert fp.choose_geo({"0.4": 1.93, "0.6": 2.82, "0.8": 4.50}) == 0.6
    assert fp.choose_geo({"0.4": 3.0, "0.6": 2.0, "0.8": 4.0}) == 0.4            # the smallest that reaches it, not the first that does not fail
    assert fp.choose_geo({"0.4": 1.0, "0.6": 2.0, "0.8": 2.5}) == 0.8            # the minimum itself counts
    assert fp.choose_geo({"0.4": 1.0, "0.6": 2.0, "0.8": 2.49}) is None          # nothing reaches it: the grid is not widened


def test_cascade_is_the_smallest_value_that_reaches_the_minimum_and_stays_within_the_branching_limit():
    assert fp.choose_cascade({"0.05": 0.09, "0.1": 0.17, "0.15": 0.24, "0.2": 0.29}) == 0.1
    assert fp.choose_cascade({"0.05": 0.15, "0.1": 0.17}) == 0.05                  # the minimum itself counts
    assert fp.choose_cascade({"0.05": 0.30, "0.1": 0.10, "0.15": 0.29}) == 0.05
    assert fp.choose_cascade({"0.05": 0.09, "0.1": 0.12, "0.15": 0.14, "0.2": 0.149}) is None
    # 4 * 0.25 = 1 is above the limit 0.8, so 0.25 is never chosen however much it shows, and 0.2 (4 * 0.2 = 0.8) is allowed
    assert fp.choose_cascade({"0.05": 0.01, "0.1": 0.02, "0.15": 0.03, "0.2": 0.04, "0.25": 0.90}) is None
    assert fp.choose_cascade({"0.05": 0.01, "0.1": 0.02, "0.15": 0.03, "0.2": 0.16, "0.25": 0.90}) == 0.2


def test_supply_ties_in_exact_arithmetic_go_to_the_lower_ambient_then_the_lower_n_in():
    # 0.70 and 0.60 are both 0.05 from 0.65: in floating point 0.7 - 0.65 is a hair smaller than 0.65 - 0.6, which is what decided the
    # first selection run in favour of ambient 16. The rule says the lower ambient wins.
    assert abs(0.7 - 0.65) < abs(0.6 - 0.65)
    assert fp.choose_supply(FIRST_RUN_SUPPLY) == (3, 12)
    assert fp.choose_supply({"n_in=2 ambient=16": 0.70, "n_in=3 ambient=12": 0.60}) == (3, 12)
    assert fp.choose_supply({"n_in=3 ambient=12": 0.60, "n_in=2 ambient=16": 0.70}) == (3, 12)          # the order of the dictionary is no part of the rule
    assert fp.choose_supply({"n_in=4 ambient=12": 0.70, "n_in=3 ambient=12": 0.60}) == (3, 12)          # equal ambient: the lower n_in
    assert fp.choose_supply({"n_in=3 ambient=12": 0.70, "n_in=4 ambient=12": 0.60}) == (3, 12)


def test_supply_takes_the_closest_to_the_target_inside_the_range_and_nothing_outside_it():
    assert fp.choose_supply({"n_in=2 ambient=16": 0.65, "n_in=3 ambient=12": 0.60}) == (2, 16)           # closeness first, ambient only breaks ties
    assert fp.choose_supply({"n_in=2 ambient=16": 0.66, "n_in=3 ambient=12": 0.60, "n_in=4 ambient=4": 0.80}) == (2, 16)
    # both settings lie outside the range, however near the target one of them may be
    assert fp.choose_supply({"n_in=2 ambient=8": 0.49, "n_in=4 ambient=12": 0.90}) is None
    assert fp.choose_supply({"n_in=2 ambient=8": 0.49, "n_in=4 ambient=12": 0.90, "n_in=3 ambient=16": 0.84}) == (3, 16)
    assert fp.choose_supply({"n_in=2 ambient=8": 0.50}) == (2, 8)                                        # the ends of the range count
    assert fp.choose_supply({"n_in=2 ambient=8": 0.85}) == (2, 8)
    assert fp.choose_supply({"n_in=2 ambient=8": 51 / 60}) == (2, 8)                                     # 51 of 60 is 0.85
    assert fp.choose_supply({"n_in=2 ambient=8": 0.0, "n_in=3 ambient=8": 1.0}) is None


def test_the_check_seeds_must_not_overlap_the_selection_seeds_and_must_be_development_seeds(tmp_path):
    rec = _record(tmp_path)
    with pytest.raises(SystemExit, match="overlap"):
        fp.primary(rec, out=None, seeds=3, start=700098)               # 700098 to 700100 are selection seeds
    with pytest.raises(SystemExit, match="outside the development range"):
        fp.primary(rec, out=None, seeds=3, start=700999)               # 701000 is not a development seed
    with pytest.raises(SystemExit, match="outside the development range"):
        fp.seed_list(2, 700000)


def test_a_frozen_setting_that_is_not_what_the_rule_gives_from_its_evidence_is_refused(tmp_path):
    path = _record(tmp_path)
    rec = json.load(open(path))
    rec["chosen"]["ambient"], rec["chosen"]["n_in"] = 16, 2           # the first selection run's choice, from the same evidence
    rec["params"]["ambient"], rec["params"]["n_in"] = 16, 2
    json.dump(rec, open(path, "w"))
    with pytest.raises(SystemExit, match="not what SR-1 gives"):
        fp.primary(path, out=None, seeds=1, start=700501)
    rec = json.load(open(_record(tmp_path)))
    rec["params"]["geo"] = 0.8                                       # the parameters used differ from the setting recorded as chosen
    json.dump(rec, open(path, "w"))
    with pytest.raises(SystemExit, match="not what SR-1 gives"):
        fp.primary(path, out=None, seeds=1, start=700501)


def test_old_files_have_their_s_relabelled_p_and_new_files_are_left_alone(tmp_path):
    rows = [{"arm": "R", "seed": 1}, {"arm": "S", "seed": 1}, {"arm": "N", "seed": 1}]
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    json.dump({"meta": {}, "rows": rows}, open(old, "w"))
    json.dump({"meta": {"format": 2}, "rows": rows}, open(new, "w"))
    assert [r["arm"] for r in fp.load(old)["rows"]] == ["R", "P", "N"]
    assert fp.load(old)["meta"]["relabelled_S_to_P"] is True
    assert [r["arm"] for r in fp.load(new)["rows"]] == ["R", "S", "N"]
    assert fp.lifetime_of({"lifetime": 7, "extinct_at": 9}, 100) == 7
    assert fp.lifetime_of({"extinct_at": 9}, 100) == 9 and fp.lifetime_of({"extinct_at": None}, 100) == 100


def test_the_primary_run_and_its_report_work_end_to_end_on_a_tiny_case(tmp_path, capsys):
    path = _record(tmp_path)
    out = tmp_path / "primary.json"
    meta, rows = fp.primary(path, out=str(out), workers=1, seeds=2, start=700501)
    assert meta["arms"] == ["R", "N", "S", "P"] and meta["seeds"] == [700501, 700502, 2] and len(rows) == 8
    assert {(r["seed"], r["arm"]) for r in rows} == {(s, a) for s in (700501, 700502) for a in ("R", "N", "S", "P")}
    assert not any("vi" in r for r in rows if r["arm"] == "P")                                          # the diagnostic arm is not forked
    for r in rows:
        if "vi" in r:                                                                                   # forked only while a loop is alive at the fork tick
            assert r["fork_at"] == 400 and 0.0 <= r["vi"] <= 1.0 and set(r["vi_profile"]) == set(fp.fm.PERTURBATIONS)
    result = fp.primary_report(str(out))
    text = capsys.readouterr().out
    for heading in ("P1  R minus N", "P2  R minus S", "viability index", "G5 gate"):
        assert heading in text
    assert result["g5"]["evaluated"] is False                                                           # T is too short for a usable series


def test_the_g5_series_is_kept_only_for_a_run_with_a_loop_alive_throughout_the_window():
    base = dict(T=1100, n0=8, birth=False)
    dying = fp.evaluate(("t", dict(base, ambient=4, n_in=1), 700501, 500, None, ("R",)))[0]
    # the population is gone part way through the last 1,000 ticks, so its differences vary for a while and then are all zero: unusable
    assert dying["alive"] is False and 100 < dying["lifetime"] < 1100 and dying["g5_series"] is None
    rich = fp.evaluate(("t", dict(base, ambient=40, n_in=4), 700501, 500, None, ("R",)))[0]
    assert rich["alive"] is True and len(rich["g5_series"]) == 1000 and set(rich["g5_series"]) == {0, 1, 2, 3}


def _record(tmp_path):
    """A frozen-setting file with the evidence of the first selection run and a tiny model (T = 600), for the tests above."""
    chosen = {"geo": 0.6, "cascade": 0.1, "n_in": 3, "ambient": 12}
    params = dict(fp.SR1["fixed"], **chosen)
    params["T"] = 600
    rec = {"rule": "SR-1", "dev_only": True, "params": params, "chosen": chosen,
           "evidence": {"geo": {"0.4": 1.93, "0.6": 2.82, "0.8": 4.50}, "cascade": {"0.05": 0.09, "0.1": 0.17, "0.15": 0.24, "0.2": 0.29},
                        "supply": FIRST_RUN_SUPPLY},
           "check_seeds": [700501, 2], "fork_h": 200, "fork_reps": 2, "window": 100}
    path = tmp_path / "frozen.json"
    json.dump(rec, open(path, "w"))
    return str(path)
