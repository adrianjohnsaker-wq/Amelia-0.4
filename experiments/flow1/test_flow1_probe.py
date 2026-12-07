"""FLOW-1 stage 0: tests of the development probe's decisions, each on a case whose answer is known. DEVELOPMENT ONLY.

The probe's three selection steps (SR-1), its choice of the ambient for P1 (SR-2) and its choice of doses (SR-3) are pure functions of
stored evidence, so they can be tested without running a model. The supply case that exposed a tie decided by rounding error in the
first selection run is kept here as a regression test; the same tie is tested for the ambient and for the doses. SR-3 stopped at the SR-1
setting (no dose of "starve" gets half of the replicates to fail), and its amendment A1, which goes on with the nearest dose and flags
the kind, is tested here too, including the reuse of the evidence of the file that stopped.

Run from this directory:   python3 -m pytest -q -p no:cacheprovider test_flow1_probe.py
"""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import flow1_measures as fx                   # noqa: E402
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
        fp.primary(rec, out=None, seeds=3, start=701999)               # 702000 is not a development seed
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
    assert meta["fork"] == [200, 2, None] or meta["fork"] == (200, 2, None)                           # no calibration: the default battery
    assert meta["setting_rule"] == "SR-1" and meta["calibration"] is None and meta["format"] == 4
    assert all(set(r["account"]) == set(fp.ACCOUNT_COLUMNS) and r["account_from"] == 300 for r in rows)    # T = 600: half of it is left out
    assert {(r["seed"], r["arm"]) for r in rows} == {(s, a) for s in (700501, 700502) for a in ("R", "N", "S", "P")}
    assert not any("vi" in r for r in rows if r["arm"] == "P")                                          # the diagnostic arm is not forked
    for r in rows:
        if "vi" in r:                                                                                   # forked only while a loop is alive at the fork tick
            assert r["fork_at"] == 400 and 0.0 <= r["vi"] <= 1.0 and set(r["vi_profile"]) == set(fp.fm.PERTURBATIONS)
    result = fp.primary_report(str(out))
    text = capsys.readouterr().out
    for heading in ("P1  R minus N", "P2  R minus S", "P3  R minus P", "viability index", "G5 gate", "the fixed battery of the second version",
                    "entropy account (per tick over ticks 300..599"):
        assert heading in text
    assert result["g5"]["evaluated"] is False                                                           # T is too short for a usable series
    assert set(result["account"]["means"]) == {"R", "N", "S", "P"} and result["account"]["from"] == 300


def test_the_g5_series_is_kept_only_for_a_run_with_a_loop_alive_throughout_the_window():
    base = dict(T=1100, n0=8, birth=False)
    dying = fp.evaluate(("t", dict(base, ambient=4, n_in=1), 700501, 500, None, ("R",)))[0]
    # the population is gone part way through the last 1,000 ticks, so its differences vary for a while and then are all zero: unusable
    assert dying["alive"] is False and 100 < dying["lifetime"] < 1100 and dying["g5_series"] is None
    rich = fp.evaluate(("t", dict(base, ambient=40, n_in=4), 700501, 500, None, ("R",)))[0]
    assert rich["alive"] is True and len(rich["g5_series"]) == 1000 and set(rich["g5_series"]) == {0, 1, 2, 3}


# ---------------------------------------------------------------------------------------------------------------------------
# SR-2: the ambient for P1 (the heat arm alone)
# ---------------------------------------------------------------------------------------------------------------------------

SR2_SHARES = {"16": 0.0, "18": 0.0, "20": 0.0, "22": 0.03, "24": 0.2, "26": 0.45, "28": 0.62, "30": 0.8, "32": 1.0, "34": 1.0, "36": 1.0,
              "38": 1.0, "40": 1.0}


def test_ambient_takes_the_share_closest_to_a_half_inside_the_range():
    assert fp.choose_ambient(SR2_SHARES) == 26                                                   # 0.45 is 0.05 away, 0.62 is 0.12
    assert fp.choose_ambient(dict(SR2_SHARES, **{"28": 0.5})) == 28                              # closeness first, ambient only breaks ties
    assert fp.choose_ambient({"24": 0.35, "30": 0.5, "32": 0.69}) == 30
    assert fp.choose_ambient({str(a): 0.0 for a in range(16, 41, 2)}) is None                     # the heat arm never lives: nothing is chosen
    assert fp.choose_ambient({str(a): 1.0 for a in range(16, 41, 2)}) is None                     # it always lives: nothing either
    assert fp.choose_ambient({"24": 0.2, "26": 0.8}) is None                                      # both lie outside the range, however near the target


def test_ambient_range_ends_count_and_values_off_the_grid_do_not():
    assert fp.choose_ambient({"24": 0.30}) == 24 and fp.choose_ambient({"24": 0.70}) == 24        # the ends of the range count
    assert fp.choose_ambient({"24": 0.29}) is None and fp.choose_ambient({"24": 0.71}) is None
    assert fp.choose_ambient({"24": 18 / 60}) == 24 and fp.choose_ambient({"24": 42 / 60}) == 24    # 18 of 60 is 0.30, 42 of 60 is 0.70
    assert fp.choose_ambient({"17": 0.5, "42": 0.5}) is None                                      # the grid is 16, 18, ..., 40
    assert fp.SR2["ambient_grid"] == tuple(range(16, 41, 2)) and fp.SR2["alive_target"] == 0.5 and fp.SR2["alive_range"] == (0.3, 0.7)


def test_ambient_ties_go_to_the_lower_ambient_whatever_the_rounding_error_says():
    # 0.55 and 0.45 are both 0.05 from the target; in floating point 0.55 - 0.5 is a hair larger than 0.5 - 0.45, which would hand the
    # higher ambient the win if the distances were compared as they come: the same trap as the supply tie of the first selection run
    assert abs(0.45 - 0.5) < abs(0.55 - 0.5)
    assert fp.choose_ambient({"24": 0.55, "26": 0.45}) == 24
    assert fp.choose_ambient({"26": 0.45, "24": 0.55}) == 24                                      # the order of the dictionary is no part of the rule
    assert fp.choose_ambient({"24": 0.45, "26": 0.55}) == 24


# ---------------------------------------------------------------------------------------------------------------------------
# SR-3: the doses at which half of the replicates fail
# ---------------------------------------------------------------------------------------------------------------------------

def test_dose_takes_the_share_closest_to_a_half_inside_the_range():
    curve = {"0.02": 0.99, "0.05": 0.97, "0.1": 0.9, "0.15": 0.8, "0.2": 0.7, "0.25": 0.6, "0.3": 0.52, "0.4": 0.3, "0.5": 0.1}
    assert fp.choose_dose(curve) == 0.3
    assert fp.choose_dose({"0.2": 0.9, "0.3": 0.4, "0.4": 0.3}) == 0.3
    assert fp.choose_dose({"0.2": 0.9, "0.3": 0.1}) is None                                       # a step: no dose has a share in [0.25, 0.75]
    assert fp.choose_dose({"0.2": 0.0, "0.3": 0.0}) is None and fp.choose_dose({"0.2": 1.0}) is None
    assert fp.choose_dose({"0.13": 0.5}) is None                                                  # a dose off the grid is not one of the rule's
    assert fp.choose_dose({"0.25": 0.25}) == 0.25 and fp.choose_dose({"0.25": 0.75}) == 0.25        # the ends of the range count
    assert fp.choose_dose({"0.25": 0.2499}) is None and fp.choose_dose({"0.25": 0.7501}) is None
    assert fp.SR3["target"] == 0.5 and fp.SR3["range"] == (0.25, 0.75) and fp.SR3["kinds"] == ("cull", "starve", "thin")
    assert list(fp.SR3["grid"]) == sorted(fp.SR3["grid"]) and 0 < fp.SR3["grid"][0] and fp.SR3["grid"][-1] < 1.0
    assert all(repr(d) == repr(float(repr(d))) for d in fp.SR3["grid"])                            # doses survive being written as text and read back


def test_dose_ties_go_to_the_lower_dose_whatever_the_rounding_error_says():
    assert abs(0.45 - 0.5) < abs(0.55 - 0.5)
    assert fp.choose_dose({"0.2": 0.55, "0.3": 0.45}) == 0.2
    assert fp.choose_dose({"0.3": 0.45, "0.2": 0.55}) == 0.2
    assert fp.choose_dose({"0.2": 0.45, "0.3": 0.55}) == 0.2


def test_the_nearest_dose_is_the_rules_dose_where_there_is_one_and_is_flagged_where_there_is_none():
    import numpy as np
    inside = {"0.02": 0.99, "0.05": 0.97, "0.1": 0.9, "0.15": 0.8, "0.2": 0.7, "0.25": 0.6, "0.3": 0.52, "0.4": 0.3, "0.5": 0.1}
    assert fp.choose_dose_nearest(inside) == (0.3, True)
    assert fp.choose_dose_nearest({"0.25": 0.25}) == (0.25, True) and fp.choose_dose_nearest({"0.25": 0.75}) == (0.25, True)       # the ends count
    assert fp.choose_dose_nearest({"0.25": 0.2499}) == (0.25, False) and fp.choose_dose_nearest({"0.25": 0.7501}) == (0.25, False)
    # no dose in range: the nearest, and the flag. A step (0.4 from the target on both sides): the tie goes to the lower dose
    assert fp.choose_dose_nearest({"0.2": 0.9, "0.3": 0.1}) == (0.2, False) and fp.choose_dose_nearest({"0.3": 0.1, "0.2": 0.9}) == (0.2, False)
    # a plateau (the starve curve of the SR-1 setting, from the second half of the grid): the lowest share, and the lower dose of the tie
    plateau = {"0.8": 0.8607, "0.85": 0.8797, "0.9": 0.8038, "0.95": 0.8291, "0.98": 0.7848, "0.99": 0.7848}
    assert fp.choose_dose_nearest(plateau) == (0.98, False) and fp.choose_dose(plateau) is None
    assert fp.choose_dose_nearest({"0.2": 1.0, "0.3": 1.0, "0.4": 1.0}) == (0.2, False)              # a curve that never bites: the lowest dose
    assert fp.choose_dose_nearest({"0.2": 0.0, "0.3": 0.0}) == (0.2, False)
    # ties in exact arithmetic are decided by the dose, not by rounding error
    assert fp.choose_dose_nearest({"0.2": 0.55, "0.3": 0.45}) == (0.2, True) and fp.choose_dose_nearest({"0.3": 0.45, "0.2": 0.55}) == (0.2, True)
    assert fp.choose_dose_nearest({"0.2": 0.45, "0.3": 0.55}) == (0.2, True)
    # a dose off the grid is not one of the rule's; a share that is not a number is not a share; nothing at all is nothing
    assert fp.choose_dose_nearest({"0.13": 0.5}) == (None, False) and fp.choose_dose_nearest({}) == (None, False)
    assert fp.choose_dose_nearest({"0.2": float("nan"), "0.3": 0.9}) == (0.3, False) and fp.choose_dose_nearest({"0.2": float("nan")}) == (None, False)
    # wherever the strict rule finds a dose the amended rule finds the same one, and says it is in range (the range is symmetric about the target)
    assert fp.SR3["range"][0] + fp.SR3["range"][1] == 2 * fp.SR3["target"]
    rng = np.random.default_rng(5)
    levels = [0.0, 0.1, 0.2, 0.3, 0.45, 0.55, 0.7, 0.8, 0.9, 1.0]                                    # four of the ten lie in the range
    found = 0
    for _ in range(400):
        picks = rng.choice(len(fp.SR3["grid"]), size=int(rng.integers(1, 4)), replace=False)          # one to three doses of the grid
        curve = {repr(fp.SR3["grid"][i]): float(rng.choice(levels)) for i in picks}
        strict = fp.choose_dose(curve)
        dose, on_target = fp.choose_dose_nearest(curve)
        if strict is not None:
            found += 1
            assert (dose, on_target) == (strict, True)
        else:
            assert on_target is False and dose in [fp.SR3["grid"][i] for i in picks]
    assert 100 < found < 350                                                                        # both cases were met, often


def test_off_target_kinds_by_hand():
    def run(seed, cull, starve, thin, arm="R", alive=True):
        row = {"arm": arm, "seed": seed, "alive_t0": alive}
        if alive:
            row.update({"none": [True] * 4, "cull": {"0.5": cull, "0.9": [False] * 4}, "starve": {"0.5": starve}, "thin": {"0.5": thin}})
        return row
    chosen = {"cull": 0.5, "starve": 0.5, "thin": 0.5}
    # pooled shares of four replicates: cull 1/4, starve 3/4 and thin 2/4. Both ends of the range count as on target.
    ends = [run(1, [True, False, False, False], [True, True, True, False], [True, False, True, False])]
    assert fp.off_target_kinds(ends, ("R",), chosen) == []
    # 0 and 1 are outside it, and a kind is named once however many runs there are
    out = [run(1, [False] * 4, [True] * 4, [True, False, True, False]), run(2, [False] * 4, [True] * 4, [True, False, False, True])]
    assert fp.off_target_kinds(out, ("R",), chosen) == ["cull", "starve"]
    # eight replicates pooled over two runs: 2/8 and 6/8 are the ends, 1/8 and 7/8 are outside
    two = [run(1, [True, False, False, False], [True, True, True, False], [True, False, True, False]),
           run(2, [True, False, False, False], [True, True, True, False], [True, False, True, False])]
    assert fp.off_target_kinds(two, ("R",), chosen) == []
    just_out = [run(1, [True, False, False, False], [True, True, True, True], [True, False, True, False]),
                run(2, [False, False, False, False], [True, True, True, False], [True, False, True, False])]
    assert fp.off_target_kinds(just_out, ("R",), chosen) == ["cull", "starve"]                          # 1/8 and 7/8
    # the share is read at the chosen dose, over the arms given, and runs with no loop alive at the fork tick count for nothing
    assert fp.off_target_kinds(ends, ("R",), dict(chosen, cull=0.9)) == ["cull"]
    assert fp.off_target_kinds(ends + [run(3, [False] * 4, [False] * 4, [False] * 4, arm="S")], ("R",), chosen) == []
    assert fp.off_target_kinds(ends + [run(3, None, None, None, alive=False)], ("R",), chosen) == []


def test_pooling_the_replicates_of_the_reference_runs_by_hand():
    runs = [
        {"arm": "R", "seed": 1, "alive_t0": True, "none": [True, True],
         "cull": {"0.5": [True, False], "0.9": [False, False]}, "starve": {"0.5": [True, True]}, "thin": {"0.5": [False, False]}},
        {"arm": "S", "seed": 1, "alive_t0": True, "none": [True, False],
         "cull": {"0.5": [True, True], "0.9": [False, True]}, "starve": {"0.5": [True, False]}, "thin": {"0.5": [False, True]}},
        {"arm": "R", "seed": 2, "alive_t0": False},                                               # no loop alive at the fork tick: forked nowhere
    ]
    both = fp.pool_runs(runs)
    assert both["runs"] == 2 and both["none"] == 0.75
    assert both["shares"]["cull"] == {"0.5": 0.75, "0.9": 0.25} and both["shares"]["starve"] == {"0.5": 0.75} and both["shares"]["thin"] == {"0.5": 0.25}
    only_r = fp.pool_runs(runs, arms=("R",))
    assert only_r["runs"] == 1 and only_r["shares"]["cull"] == {"0.5": 0.5, "0.9": 0.0} and only_r["none"] == 1.0
    none_left = fp.pool_runs(runs, arms=("N",))
    assert none_left["runs"] == 0 and none_left["shares"]["cull"] == {}


# ---------------------------------------------------------------------------------------------------------------------------
# the frozen files of the two settings, and the calibration files
# ---------------------------------------------------------------------------------------------------------------------------

def test_a_second_setting_that_is_not_what_sr2_gives_from_its_evidence_is_refused(tmp_path):
    rec = _record_p1()
    fp.check_frozen(rec)                                                                          # as built: accepted
    assert rec["chosen"] == {"ambient": 26} and rec["params"]["ambient"] == 26 and rec["params"]["n_in"] == 3
    for change, how in (({"chosen": {"ambient": 28}}, "chosen ambient is another one than the evidence gives"),
                        ({"params": dict(rec["params"], ambient=28)}, "the parameters use another ambient than the chosen one"),
                        ({"params": dict(rec["params"], geo=0.8)}, "another parameter than the ambient differs from the SR-1 setting"),
                        ({"evidence": {"alive_share": dict(SR2_SHARES, **{"24": 0.5})}}, "the evidence now gives 24")):
        with pytest.raises(SystemExit, match="not what SR-2 gives"):
            fp.check_frozen(dict(rec, **change))
    with pytest.raises(SystemExit, match="not what SR-2 gives"):                                  # a stopped selection leaves no setting
        fp.check_frozen(dict(rec, chosen=None, params=None, evidence={"alive_share": {str(a): 0.0 for a in range(16, 41, 2)}}))
    path = tmp_path / "frozen_p1.json"
    json.dump(dict(rec, params=dict(rec["params"], geo=0.8)), open(path, "w"))
    with pytest.raises(SystemExit, match="not what SR-2 gives"):
        fp.primary(str(path), out=None, seeds=1, start=700501)


def test_a_calibration_that_is_not_what_sr3_gives_from_its_evidence_is_refused():
    rec = _record_p2()
    cal = _synthetic_calibration(rec["params"])
    assert cal["chosen"] == {"cull": 0.5, "starve": 0.4, "thin": 0.25, "shift": 1.0}
    assert fp.check_calibration(cal, rec["params"], 200, 2) == cal["chosen"]
    for change, how in (({"chosen": dict(cal["chosen"], cull=0.6)}, "a dose that the evidence does not give"),
                        ({"chosen": dict(cal["chosen"], shift=0.5)}, "a shift that is not the largest displacement"),
                        ({"params": dict(rec["params"], ambient=13)}, "made at another setting"),
                        ({"h": 300}, "made at another horizon"), ({"reps": 4}, "made with another number of replicates"),
                        ({"rule": "SR-2"}, "made by another rule"),
                        ({"setting_rule": "SR-2"}, "reference runs of the other setting")):
        with pytest.raises(SystemExit, match="refusing"):
            fp.check_calibration(dict(cal, **change), rec["params"], 200, 2)
    with pytest.raises(SystemExit, match="reference runs SR-3 declares"):                         # runs from seeds that are not the declared ones
        fp.check_calibration(dict(cal, runs=[dict(r, seed=r["seed"] + 500) for r in cal["runs"]]), rec["params"], 200, 2)
    with pytest.raises(SystemExit, match="reference runs SR-3 declares"):                         # one arm of the reference missing
        fp.check_calibration(dict(cal, runs=[r for r in cal["runs"] if r["arm"] == "R"]), rec["params"], 200, 2)
    stuck = dict(cal, runs=[dict(r, cull={d: [False] * 2 for d in r["cull"]}) for r in cal["runs"]], chosen=None)      # nothing persists: no dose in range
    with pytest.raises(SystemExit, match="not what SR-3 gives"):                                   # a file that stopped (the rule as first declared) is no calibration
        fp.check_calibration(stuck, rec["params"], 200, 2)
    # a cull that never bites (every replicate persists at every dose): no dose is in range, the nearest is the lowest of the tie, and a file
    # that carries it is accepted (amendment A1); the dose the evidence gave before is no longer the one
    flat = dict(cal, runs=[dict(r, cull={d: [True] * 2 for d in r["cull"]}) for r in cal["runs"]])
    assert fp.check_calibration(dict(flat, chosen=dict(cal["chosen"], cull=0.02)), rec["params"], 200, 2)["cull"] == 0.02
    assert fp.off_target_kinds(flat["runs"], flat["reference_arms"], dict(cal["chosen"], cull=0.02)) == ["cull"]
    assert fp.off_target_kinds(cal["runs"], cal["reference_arms"], cal["chosen"]) == []
    with pytest.raises(SystemExit, match="not what SR-3 gives"):
        fp.check_calibration(dict(flat, chosen=cal["chosen"]), rec["params"], 200, 2)


def test_the_selection_seeds_of_every_rule_are_kept_apart_from_the_check_seeds(tmp_path):
    sel = fp.selection_seeds()
    assert min(sel) == 700001 and max(sel) == 700100 and len(sel) == 100                           # SR-1's substrate seeds, SR-2's, SR-3's: all within them
    assert not sel & set(range(*(lambda f, n: (f, f + n))(*fp.SR1["check_seeds"])))
    path = _record(tmp_path)
    with pytest.raises(SystemExit, match="overlap"):
        fp.primary(path, out=None, seeds=3, start=700098)


def test_doses_reach_the_forks_of_a_run_through_evaluate():
    params = _record_p2()["params"]
    kill = fp.evaluate(("t", params, 700501, 100, (200, 2, {"cull": 1.0}), ("R",)))[0]
    default = fp.evaluate(("t", params, 700501, 100, (200, 2), ("R",)))[0]
    assert "vi" in default and default["vi_profile"]["none"] == 1.0
    assert kill["vi_profile"]["cull"] == 0.0 and kill["vi_profile"]["none"] == default["vi_profile"]["none"]       # every loop culled: no replicate persists
    assert kill["lifetime"] == default["lifetime"] and kill["uptake"] == default["uptake"]                     # the run itself does not depend on the forks
    assert fp.evaluate(("t", params, 700501, 100, (200, 2, None), ("R",)))[0]["vi_profile"] == default["vi_profile"]


# ---------------------------------------------------------------------------------------------------------------------------
# the rules run end to end on a tiny model
# ---------------------------------------------------------------------------------------------------------------------------

def test_sr2_end_to_end_on_a_tiny_model_writes_a_file_that_checks_against_itself(tmp_path):
    base = _record(tmp_path)
    tiny = dict(fp.SR2, ambient_grid=(16, 20), seeds=(700001, 2), alive_range=(0.0, 1.0))             # a short grid and a range that takes anything
    out = tmp_path / "frozen_p1.json"
    rec = fp.select_p1(base, out=str(out), workers=1, rule=tiny)
    # at T = 600 the heat arm is alive at the horizon in seed 700002 but not in 700001 at ambient 16, and in both at ambient 20, while arm R
    # lives in both seeds at both: the shares are those of the heat arm, which is what the rule reads, and 16 is exactly on the target
    assert rec["evidence"]["alive_share"] == {"16": 0.5, "20": 1.0}
    assert rec["chosen"] == {"ambient": 16} and rec["params"] == dict(rec["sr1_params"], ambient=16)
    assert rec["sr1_params"] == json.load(open(base))["params"] and rec["arms"] == ["R", "N", "S"] and rec["check_seeds"] == [700501, 2]
    assert fp.fm.run_arm(fp.fm.make_substrate(fp.fm.Params(**rec["params"]), 700001), "R").series["n_alive"][-1] > 0      # R is alive there: it is not what was read
    json.load(open(out))
    fp.check_frozen(json.load(open(out)), sr2=tiny)
    with pytest.raises(SystemExit, match="refusing"):                                                 # SR-2 starts from SR-1's file, not from its own
        fp.select_p1(str(out), out=None, workers=1, rule=tiny)


def test_sr2_stops_and_says_so_when_no_ambient_is_in_range_but_keeps_the_evidence(tmp_path):
    base = _record(tmp_path)
    tiny = dict(fp.SR2, ambient_grid=(16, 18), seeds=(700001, 2), alive_range=(0.9, 0.95))           # no share of two seeds can be 0.9 to 0.95
    out = tmp_path / "frozen_p1.json"
    with pytest.raises(SystemExit, match="not widened"):
        fp.select_p1(base, out=str(out), workers=1, rule=tiny)
    kept = json.load(open(out))
    assert kept["chosen"] is None and set(kept["evidence"]["alive_share"]) == {"16", "18"}


def test_sr3_end_to_end_on_a_tiny_model_reproduces_the_forks_of_a_run(tmp_path):
    base = _record(tmp_path)
    tiny = dict(fp.SR3, grid=(0.3, 0.9), range=(0.0, 1.0), reference={"SR-1": {"arms": ("R", "S"), "seeds": (700001, 3)},
                                                                      "SR-2": {"arms": ("N",), "seeds": (700001, 3)}})
    out = tmp_path / "cal.json"
    cal = fp.calibrate(base, out=str(out), workers=1, rule=tiny)
    assert cal["setting_rule"] == "SR-1" and cal["h"] == 200 and cal["reps"] == 2 and cal["reference_arms"] == ["R", "S"]
    assert [(r["seed"], r["arm"]) for r in cal["runs"]] == [(s, a) for s in (700001, 700002, 700003) for a in ("R", "S")]
    alive = [r for r in cal["runs"] if r["alive_t0"]]
    assert alive, "the tiny model should keep a loop alive at the fork tick in some run"
    for r in cal["runs"]:
        assert ("none" in r) == r["alive_t0"]
    # the shares are the pooled replicates, and the chosen doses follow from them by the rule
    pooled = fp.pool_runs(cal["runs"], tiny["kinds"], ("R", "S"))
    for kind in tiny["kinds"]:
        assert cal["chosen"][kind] == fp.choose_dose(pooled["shares"][kind], tiny)
        assert cal["achieved"][kind] == pooled["shares"][kind][repr(cal["chosen"][kind])]
    assert cal["chosen"]["shift"] == 1.0 and cal["pooled"]["runs_alive_at_fork_tick"] == len(alive)
    # a calibration run is a run to the fork tick and its forks: the same forks a full run makes there, replicate by replicate
    p = fp.fm.Params(**cal["params"])
    for r in alive[:2]:
        sub = fp.fm.make_substrate(p, r["seed"])
        full = fp.fm.run_arm(sub, r["arm"], fork_at=p.T - 200, m=2, doses={"cull": 0.3, "starve": 0.9, "thin": 0.3}).forks
        assert r["none"] == full["none"] and r["cull"]["0.3"] == full["cull"] and r["starve"]["0.9"] == full["starve"] and r["thin"]["0.3"] == full["thin"]
        assert r["cull"]["0.9"] == fp.fm.run_arm(sub, r["arm"], fork_at=p.T - 200, m=2, doses={"cull": 0.9}).forks["cull"]
    json.load(open(out))
    assert fp.check_calibration(json.load(open(out)), cal["params"], 200, 2, rule=tiny) == cal["chosen"]


def test_sr3_amended_goes_on_with_the_nearest_dose_and_flags_a_kind_with_no_dose_in_range(tmp_path):
    base = _record(tmp_path)
    # one reference run (arm R, seed 700001: 23 loops alive at the fork tick) with two replicates: a pooled share can only be 0, a half or 1, so
    # no dose of the grid can have a share in (0.6, 0.9), and the rule as first declared would have stopped; the amended rule goes on
    tiny = dict(fp.SR3, grid=(0.3, 0.6), range=(0.6, 0.9), reference={"SR-1": {"arms": ("R",), "seeds": (700001, 1)},
                                                                       "SR-2": {"arms": ("N",), "seeds": (700001, 1)}})
    out = tmp_path / "cal.json"
    cal = fp.calibrate(base, out=str(out), workers=1, rule=tiny)
    assert len(cal["runs"]) == 1 and cal["runs"][0]["alive_t0"] and cal["setting_rule"] == "SR-1" and cal["amendment"] == "A1"
    pooled = fp.pool_runs(cal["runs"], tiny["kinds"], ("R",))["shares"]
    assert all(v in (0.0, 0.5, 1.0) for kind in tiny["kinds"] for v in pooled[kind].values())
    assert cal["off_target"] == list(tiny["kinds"]) and all(fp.choose_dose(pooled[k], tiny) is None for k in tiny["kinds"])
    for kind in tiny["kinds"]:
        assert cal["chosen"][kind] == fp.choose_dose_nearest(pooled[kind], tiny)[0] and cal["achieved"][kind] == pooled[kind][repr(cal["chosen"][kind])]
    assert cal["chosen"]["shift"] == 1.0
    kept = json.load(open(out))
    assert kept["chosen"] == cal["chosen"] and kept["off_target"] == cal["off_target"] and kept["runs_from"] is None
    assert fp.check_calibration(kept, kept["params"], 200, 2, rule=tiny) == cal["chosen"]
    with pytest.raises(SystemExit, match="not what SR-3 gives"):                                       # the stop file of the rule as first declared
        fp.check_calibration(dict(kept, chosen=None), kept["params"], 200, 2, rule=tiny)


def test_sr3_still_stops_when_no_reference_run_has_a_loop_alive_at_the_fork_tick_and_keeps_the_evidence(tmp_path):
    base = _record(tmp_path)
    # the heat arm is extinct long before the fork tick in the tiny model at this setting: nothing is forked, nothing is pooled
    tiny = dict(fp.SR3, grid=(0.3,), reference={"SR-1": {"arms": ("N",), "seeds": (700001, 2)}, "SR-2": {"arms": ("N",), "seeds": (700001, 2)}})
    out = tmp_path / "cal.json"
    with pytest.raises(SystemExit, match="nothing to calibrate"):
        fp.calibrate(base, out=str(out), workers=1, rule=tiny)
    kept = json.load(open(out))
    assert kept["chosen"] is None and kept["off_target"] == [] and not any(r["alive_t0"] for r in kept["runs"]) and len(kept["runs"]) == 2


def test_calibrate_from_a_file_applies_the_rule_to_its_evidence_without_running_it_again(tmp_path):
    base = _record(tmp_path)
    tiny = dict(fp.SR3, grid=(0.3, 0.9), range=(0.0, 1.0), reference={"SR-1": {"arms": ("R", "S"), "seeds": (700001, 3)},
                                                                      "SR-2": {"arms": ("N",), "seeds": (700001, 3)}})
    fresh = fp.calibrate(base, out=str(tmp_path / "fresh.json"), workers=1, rule=tiny)
    # a file that stopped under the rule as first declared holds the runs and no doses
    stopped = dict(json.load(open(tmp_path / "fresh.json")), chosen=None, achieved=None, off_target=None, seconds=123.4)
    json.dump(stopped, open(tmp_path / "stopped.json", "w"))
    again = fp.calibrate(base, out=str(tmp_path / "again.json"), workers=1, rule=tiny, from_path=str(tmp_path / "stopped.json"))
    assert again["runs"] == fresh["runs"] and again["chosen"] == fresh["chosen"] and again["achieved"] == fresh["achieved"]
    assert again["off_target"] == fresh["off_target"] and again["achieved_by_arm"] == fresh["achieved_by_arm"]
    assert again["runs_from"] == "stopped.json" and again["seconds"] == 123.4                      # the time the runs took, not the time this took
    assert json.load(open(tmp_path / "again.json"))["runs_from"] == "stopped.json"
    bad = str(tmp_path / "bad.json")
    for change in ({"params": dict(stopped["params"], ambient=13)}, {"h": 100}, {"reps": 3}, {"rule": "SR-2"}, {"setting_rule": "SR-2"}):
        json.dump(dict(stopped, **change), open(bad, "w"))
        with pytest.raises(SystemExit, match="is not a calibration by SR-3"):
            fp.calibrate(base, out=None, workers=1, rule=tiny, from_path=bad)
    json.dump(dict(stopped, runs=[dict(r, seed=r["seed"] + 500) for r in stopped["runs"]]), open(bad, "w"))
    with pytest.raises(SystemExit, match="reference runs SR-3 declares"):                          # evidence from seeds the rule does not declare
        fp.calibrate(base, out=None, workers=1, rule=tiny, from_path=bad)


def test_the_family_report_on_lifetimes_worked_by_hand(tmp_path, capsys):
    # six seeds each. P1: R minus N is 500, 400, 300, 0, 0, 550: four non-zero differences, all positive, so of the 16 sign patterns one
    # (all plus) reaches the observed sum and the one-sided p is 1/16. P2: R minus S is 300, 200, -100, 0, 150, 250: five non-zero, observed
    # sum 800, and 4 of the 32 patterns have |sum| >= 800 (all plus, and each single flip of the 100, 150 or 200 alone... checked below by
    # enumeration), p = 4/32. P3: R minus P is 100, -250, 50, 0, 70, -20: observed sum -50, and 30 of the 32 patterns reach |sum| >= 50.
    p1_file = _fake_run(tmp_path / "p1.json", "SR-2", 26, {"R": [600] * 6, "N": [100, 200, 300, 600, 600, 50], "S": [600] * 6, "P": [600] * 6})
    r = [500, 250, 450, 600, 300, 400]
    p2_file = _fake_run(tmp_path / "p2.json", "SR-1", 12, {"R": r, "N": [100] * 6, "S": [200, 50, 550, 600, 150, 150],
                                                          "P": [400, 500, 400, 600, 230, 420]})
    res = fp.family_report(p1_file, p2_file)
    assert res["p"] == pytest.approx([1 / 16, 4 / 32, 30 / 32])
    assert _enumerated_p([500, 400, 300, 0, 0, 550], "greater") == 1 / 16
    assert _enumerated_p([300, 200, -100, 0, 150, 250], "two-sided") == 4 / 32
    assert _enumerated_p([100, -250, 50, 0, 70, -20], "two-sided") == 30 / 32
    # Holm: sorted 1/16 (x3), 1/8 (x2), 15/16 (x1), none needing the running maximum or the cap
    assert res["adjusted"] == pytest.approx([3 / 16, 2 / 8, 30 / 32])
    text = capsys.readouterr().out
    assert "P1" in text and "P2" in text and "P3" in text and "0.1875" in text and "0.25" in text and "0.9375" in text
    # the contrasts are taken from the right arms of the right files: swap S and P and P2 and P3 trade places
    swapped = _fake_run(tmp_path / "p2s.json", "SR-1", 12, {"R": r, "N": [100] * 6, "S": [400, 500, 400, 600, 230, 420],
                                                           "P": [200, 50, 550, 600, 150, 150]})
    again = fp.family_report(p1_file, swapped)
    assert again["p"] == pytest.approx([1 / 16, 30 / 32, 4 / 32]) and again["adjusted"] == pytest.approx([3 / 16, 30 / 32, 2 / 8])
    # the first file must be the run at the second setting and the second the run at the first, whatever arms they hold
    with pytest.raises(SystemExit, match="first file must be the primary run at the SR-2 setting"):
        fp.family_report(p2_file, p1_file)
    # a family needs its three arms
    only_r = _fake_run(tmp_path / "bad.json", "SR-1", 12, {"R": r, "S": [200] * 6})
    with pytest.raises(SystemExit, match="needs arms R and P"):
        fp.family_report(p1_file, only_r)


def test_the_calibration_report_prints_the_pooled_curves_and_the_chosen_doses(tmp_path, capsys):
    cal = _synthetic_calibration(_record_p2()["params"])
    path = tmp_path / "cal.json"
    json.dump(dict(cal, kinds=list(fp.SR3["kinds"]), achieved={"cull": 0.5, "starve": 0.5, "thin": 0.5},
                   achieved_by_arm={"R": {"cull": 0.4, "starve": 0.5, "thin": 0.6}, "S": {"cull": 0.6, "starve": 0.5, "thin": 0.4}}), open(path, "w"))
    fp.calibration_report(str(path))
    text = capsys.readouterr().out
    assert "120 of 120 reference runs had a loop alive" in text and "undisturbed: 1.000" in text
    cull = next(ln for ln in text.splitlines() if ln.startswith("  cull "))
    thin = next(ln for ln in text.splitlines() if ln.startswith("  thin "))
    assert "0.02:0.98" in cull and "0.5:0.50" in cull and "0.99:0.01" in cull                              # 1 - d at the grid doses, to 1/120
    assert "0.25:0.50" in thin and "0.5:0.00" in thin and "0.02:0.96" in thin                                # 1 - d / 0.5
    assert "cull 0.5, starve 0.4, thin 0.25, shift 1" in text and "R alone at those doses:  cull 0.400" in text
    assert "OFF TARGET" not in text                                                                   # all three kinds have a dose in range
    flat = _synthetic_calibration(_record_p2()["params"], flat=("starve",))
    assert flat["chosen"] == {"cull": 0.5, "starve": 0.02, "thin": 0.25, "shift": 1.0}
    json.dump(dict(flat, kinds=list(fp.SR3["kinds"]), achieved={"cull": 0.5, "starve": 1.0, "thin": 0.5},
                   achieved_by_arm={"R": {"cull": 0.4, "starve": 1.0, "thin": 0.6}}), open(path, "w"))
    fp.calibration_report(str(path))
    flagged = next(ln for ln in capsys.readouterr().out.splitlines() if ln.startswith("OFF TARGET"))
    assert flagged.endswith(": starve")
    json.dump(dict(flat, kinds=list(fp.SR3["kinds"]), chosen=None), open(path, "w"))                 # the file of a stop, as the rule was first declared
    fp.calibration_report(str(path))
    assert "stopped because a kind had no dose" in capsys.readouterr().out


def test_the_commands_that_write_evidence_refuse_to_replace_a_file_that_is_there(tmp_path):
    base = _record(tmp_path)
    keep = tmp_path / "keep.json"
    keep.write_text("evidence")
    for argv in (["select", "--out", str(keep)], ["select-p1", "--frozen", base, "--out", str(keep)], ["calibrate", base, "--out", str(keep)],
                 ["primary", "--frozen", base, "--out", str(keep), "--seeds", "1", "--start", "700501"]):
        with pytest.raises(SystemExit, match="refusing to overwrite"):
            fp.main(argv)
        assert keep.read_text() == "evidence"                                                         # nothing was run, nothing was replaced
    fp.main(["primary", "--frozen", base, "--out", str(keep), "--seeds", "1", "--start", "700501", "--overwrite", "--arms", "R"])
    assert json.load(open(keep))["meta"]["arms"] == ["R"]


def test_the_primary_run_with_a_calibration_forks_at_its_doses_and_the_family_is_corrected_over_three(tmp_path, capsys):
    p2_file, p1_file = _record(tmp_path), _record_p1_file(tmp_path)
    cal2 = _synthetic_calibration(json.load(open(p2_file))["params"])
    cal1 = _synthetic_calibration(json.load(open(p1_file))["params"], "SR-2")
    assert cal1["chosen"] == {"cull": 0.5, "starve": 0.4, "thin": 0.25, "shift": 1.0}
    json.dump(cal2, open(tmp_path / "cal2.json", "w"))
    json.dump(cal1, open(tmp_path / "cal1.json", "w"))
    out2, out1 = tmp_path / "p2.json", tmp_path / "p1.json"
    meta2, rows2 = fp.primary(p2_file, out=str(out2), workers=1, seeds=2, start=700501, calibration_path=str(tmp_path / "cal2.json"))
    meta1, rows1 = fp.primary(p1_file, out=str(out1), workers=1, seeds=2, start=700501, calibration_path=str(tmp_path / "cal1.json"))
    assert meta2["arms"] == ["R", "N", "S", "P"] and meta1["arms"] == ["R", "N", "S"]                  # no permutation arm at the second setting
    assert meta2["setting_rule"] == "SR-1" and meta1["setting_rule"] == "SR-2"
    assert meta2["fork"][2] == {"cull": 0.5, "starve": 0.4, "thin": 0.25, "shift": 1.0} and meta1["fork"][2] == meta2["fork"][2]
    assert meta2["calibration"]["off_target"] == [] and meta1["calibration"]["off_target"] == []
    assert {r["arm"] for r in rows1} == {"R", "N", "S"} and len(rows1) == 6
    # the forks of a run are those of run_arm at those doses, and are not those of the default battery where the doses differ
    params = json.load(open(p2_file))["params"]
    forked = [r for r in rows2 if r["arm"] == "R" and "vi" in r]
    assert forked, "the tiny model should have a loop alive at the fork tick in R for some seed"
    for r in forked:
        run = fp.fm.run_arm(fp.fm.make_substrate(fp.fm.Params(**params), r["seed"]), "R", fork_at=400, m=2,
                            doses={"cull": 0.5, "starve": 0.4, "thin": 0.25, "shift": 1.0})
        assert r["vi_profile"] == fx.viability_index(run.forks)["profile"] and r["lifetime"] == fx.lifetime(run.series["n_alive"])
    # the reports: the second setting has no P; both name the strengths used
    fp.primary_report(str(out1))
    text = capsys.readouterr().out
    assert "P1  R minus N" in text and "P2  R minus S" in text and "P3  R minus P" not in text
    assert "calibrated (SR-3): cull 0.5, starve 0.4, thin 0.25, shift 1" in text and "the SR-2 setting" in text
    fp.primary_report(str(out2))
    assert "the SR-1 setting" in capsys.readouterr().out
    # the family: P1 from the second setting's file, P2 and P3 from the first's, Holm over the three (the numbers: see the next test)
    res = fp.family_report(str(out1), str(out2))
    text = capsys.readouterr().out
    assert len(res["p"]) == 3 and res["adjusted"] == fx.holm_adjust(res["p"]) and "adjusted p" in text and "P3" in text
    with pytest.raises(SystemExit, match="refusing"):                                                 # the files in the wrong order
        fp.family_report(str(out2), str(out1))
    with pytest.raises(SystemExit, match="another setting"):                                          # a calibration made at the other setting
        fp.primary(p2_file, out=None, workers=1, seeds=1, start=700501, calibration_path=str(tmp_path / "cal1.json"))
    # a calibration with a kind off target: the run goes on at its dose and says so, in its file and in its report
    flat = _synthetic_calibration(params, flat=("starve",))
    json.dump(flat, open(tmp_path / "flat.json", "w"))
    out3 = tmp_path / "p3.json"
    meta3, _ = fp.primary(p2_file, out=str(out3), workers=1, seeds=1, start=700501, calibration_path=str(tmp_path / "flat.json"), arms=("R",))
    assert meta3["calibration"]["off_target"] == ["starve"] and meta3["fork"][2]["starve"] == 0.02
    capsys.readouterr()
    fp.primary_report(str(out3))
    assert "off target" in capsys.readouterr().out
    fp.primary_report(str(out2))
    assert "off target" not in capsys.readouterr().out


def test_the_viability_contrasts_of_the_report_say_how_many_loops_each_arm_had_at_the_fork_tick(tmp_path, capsys):
    # R and S have the same supply but not the same population: the report must not call the contrast free of size, and must give the
    # two medians (over the seeds in which both arms have a loop alive at the fork tick) in the right order
    def row(arm, seed, loops, vi):
        profile = {k: vi for k in fp.fm.PERTURBATIONS}
        return {"arm": arm, "seed": seed, "lifetime": 600, "alive": True, "extinct_at": None, "n_alive_t0": loops, "vi": vi, "vi_base": vi,
                "vi_breadth": 4, "vi_profile": profile}
    seeds = [700501 + i for i in range(5)]
    rows = [row("R", s, n, v) for s, n, v in zip(seeds, (10, 20, 30, 40, 50), (0.5, 0.6, 0.7, 0.8, 0.9))]
    rows += [row("S", s, n, v) for s, n, v in zip(seeds, (4, 6, 8, 12, 200), (0.4, 0.5, 0.5, 0.6, 0.7))]
    rows[4] = {k: v for k, v in rows[4].items() if k not in ("vi", "vi_base", "vi_breadth", "vi_profile", "n_alive_t0")}     # R, seed 5: no loop at the fork tick
    meta = {"format": 3, "setting_rule": "SR-1", "settings": {"frozen": {"T": 600, "ambient": 12}}, "fork": [200, 2, None],
            "seeds": [seeds[0], seeds[-1], 5], "calibration": None}
    path = tmp_path / "sizes.json"
    json.dump({"meta": meta, "rows": rows}, open(path, "w"))
    fp.primary_report(str(path))
    text = capsys.readouterr().out
    note = next(ln for ln in text.splitlines() if "not the same number of loops at the fork tick" in ln)
    assert "over these seeds is 25 in R and 7 in S" in note and "not size-matched" in note               # seeds 1-4 (R 10, 20, 30, 40; S 4, 6, 8, 12)
    assert "over   4 seeds with both alive at the fork tick" in text
    assert "not an abundance effect" not in text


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


def _fake_run(path, setting_rule, ambient, lifetimes, T=600):
    """A primary-run file holding only what the family report reads: the lifetimes {arm: [one per seed]} and the setting."""
    rows = [{"arm": arm, "seed": 700501 + i, "lifetime": life, "alive": life >= T, "extinct_at": None if life >= T else life}
            for arm, lives in lifetimes.items() for i, life in enumerate(lives)]
    meta = {"format": 3, "setting_rule": setting_rule, "settings": {"frozen": {"T": T, "ambient": ambient}}, "fork": [200, 2, None],
            "seeds": [700501, 700501 + len(next(iter(lifetimes.values()))) - 1, len(next(iter(lifetimes.values())))]}
    json.dump({"meta": meta, "rows": rows}, open(path, "w"))
    return str(path)


def _enumerated_p(d, alternative):
    """The sign-flip p-value by listing every sign pattern of the non-zero differences, independently of flow1_measures."""
    import itertools
    nz = [x for x in d if x != 0]
    obs = sum(nz)
    sums = [sum(s * x for s, x in zip(signs, nz)) for signs in itertools.product((1, -1), repeat=len(nz))]
    hits = sum(1 for s in sums if (s >= obs - 1e-9 if alternative == "greater" else abs(s) >= abs(obs) - 1e-9))
    return hits / len(sums)


def _record_p2():
    """The tiny SR-1 setting as a dictionary (what _record writes)."""
    chosen = {"geo": 0.6, "cascade": 0.1, "n_in": 3, "ambient": 12}
    return {"rule": "SR-1", "params": dict(fp.SR1["fixed"], T=600, **chosen), "chosen": chosen}


def _record_p1():
    """The tiny SR-2 setting as a dictionary: the SR-1 setting with the ambient the evidence gives, 26 (0.45 is the share nearest a half
    in range; 28 has 0.62)."""
    sr1 = _record_p2()
    return {"rule": "SR-2", "dev_only": True, "sr1_params": sr1["params"], "sr1_chosen": sr1["chosen"],
            "params": dict(sr1["params"], ambient=26), "chosen": {"ambient": 26}, "arms": ["R", "N", "S"],
            "evidence": {"alive_share": SR2_SHARES}, "check_seeds": [700501, 2], "fork_h": 200, "fork_reps": 2, "window": 100}


def _record_p1_file(tmp_path):
    path = tmp_path / "frozen_p1.json"
    json.dump(_record_p1(), open(path, "w"))
    return str(path)


def _synthetic_calibration(params, setting_rule="SR-1", h=200, reps=2, flat=()):
    """A calibration file made by hand over the reference runs SR-3 declares: run i of n persists at dose d when (i + 0.5) / n is below
    1 - d / s for the kind's scale s (cull 1, starve 0.8, thin 0.5), so the pooled share is 1 - d / s and a half is reached at the dose
    s / 2: cull 0.5, starve 0.4, thin 0.25 (all on the grid). A kind in `flat` never bites (every replicate persists at every dose): no dose
    is in range, the nearest is the lowest of a tie (0.02) and the kind is off target."""
    ref = fp.SR3["reference"][setting_rule]
    first, n = ref["seeds"]
    order = [(s, a) for s in range(first, first + n) for a in ref["arms"]]
    scale = {"cull": 1.0, "starve": 0.8, "thin": 0.5}
    runs = []
    for i, (seed, arm) in enumerate(order):
        row = {"arm": arm, "seed": seed, "alive_t0": True, "n_alive_t0": 5, "none": [True] * reps}
        for kind, s in scale.items():
            row[kind] = {repr(d): [True if kind in flat else bool((i + 0.5) / len(order) < 1.0 - d / s)] * reps for d in fp.SR3["grid"]}
        runs.append(row)
    shares = fp.pool_runs(runs, fp.SR3["kinds"], ref["arms"])["shares"]
    chosen = {k: fp.choose_dose_nearest(shares[k])[0] for k in fp.SR3["kinds"]}
    return {"rule": "SR-3", "dev_only": True, "setting_rule": setting_rule, "params": params, "reference_arms": list(ref["arms"]),
            "seeds": list(ref["seeds"]), "h": h, "reps": reps, "runs": runs, "chosen": dict(chosen, shift=1.0)}


# ---------------------------------------------------------------------------------------------------------------------------
# the entropy account in the primary report (format 4)
# ---------------------------------------------------------------------------------------------------------------------------

def test_each_row_of_a_run_carries_the_entropy_account_of_its_run_and_the_circulation_of_its_substrate():
    params = dict(fp.SR1["fixed"], geo=0.6, cascade=0.1, n_in=3, ambient=12, T=600)
    rows = fp.evaluate(("t", params, 700501, 100, None, ("R", "S", "N", "P")))
    p = fp.fm.Params(**params)
    sub = fp.fm.make_substrate(p, 700501)
    assert fp.burn_in_for(600) == 300 and fp.burn_in_for(6000) == fx.BURN_IN == 1000 and fp.burn_in_for(1500) == 750 and fp.burn_in_for(1) == 0
    assert [r["arm"] for r in rows] == ["R", "S", "N", "P"]
    for row in rows:
        run = fp.fm.run_arm(sub, row["arm"])
        assert row["account_from"] == 300
        assert row["account"] == fx.run_account(run, sub, 300)                                       # what the measures give for this run
        assert row["circulation"] == fx.circulation(sub, 300)
        heat = run.series["heat"]                                                                    # by hand: the rise of the heat over the window
        assert row["account"]["sigma"] == pytest.approx((heat[-1] - heat[299]) / 300.0)
        assert set(row["account"]) == set(fp.ACCOUNT_COLUMNS) and set(row["circulation"]) == set(fp.CIRCULATION_COLUMNS)
    assert len({json.dumps(r["circulation"]) for r in rows}) == 1                                    # at lam = 0 the substrate is the arms' common one
    assert len({json.dumps(r["account"]) for r in rows}) == 4                                        # and the accounts are not
    json.dumps(rows)                                                                                 # the rows can be written


def test_a_run_with_recycling_on_has_no_account_but_has_the_circulation_of_its_substrate():
    params = dict(fp.SR1["fixed"], geo=0.6, cascade=0.1, n_in=3, ambient=12, T=400, recycle=True)
    row = fp.evaluate(("t", params, 700501, 100, None, ("R",)))[0]
    assert "account" not in row and row["account_from"] == 200 and set(row["circulation"]) == set(fp.CIRCULATION_COLUMNS)


def test_a_run_whose_loops_dissolve_their_own_cells_has_the_circulation_of_the_substrate_it_made_for_itself():
    params = dict(fp.SR1["fixed"], geo=0.6, cascade=0.1, n_in=3, ambient=12, T=600, lam=0.3)
    row = fp.evaluate(("t", params, 700501, 100, None, ("R",)))[0]
    p = fp.fm.Params(**params)
    sub = fp.fm.make_substrate(p, 700501)
    run = fp.fm.run_arm(sub, "R")
    assert row["circulation"] == fx.circulation(run.substrate, 300)
    assert row["circulation"] != fx.circulation(sub, 300)                                              # not the one made without loops
    assert row["account"] == fx.run_account(run, sub, 300)


def _account_row(arm, seed, alive, **account):
    acc = {"sigma": 42.0, "stock": 700.0, "omega": 0.06, "tau": 16.0, "through": 10.0, "loop_share": 0.25, "capture": 0.3}
    acc.update(account)
    return {"arm": arm, "seed": seed, "lifetime": 600 if alive else 100, "alive": alive, "extinct_at": None if alive else 100,
            "account": acc, "account_from": 300,
            "circulation": {"freed": 30.0, "stock": 450.0, "omega_bound": 30.0 / 450.0, "tau_bound": 15.0, "mean_level": 0.7, "overflow_share": 0.01}}


def _account_file(tmp_path, rows, name="acct.json", fmt=4):
    seeds = sorted({r["seed"] for r in rows})
    meta = {"format": fmt, "setting_rule": "SR-1", "settings": {"frozen": {"T": 600, "ambient": 12}}, "fork": [200, 2, None],
            "seeds": [seeds[0], seeds[-1], len(seeds)], "calibration": None}
    path = tmp_path / name
    json.dump({"meta": meta, "rows": rows}, open(path, "w"))
    return str(path)


R_ALIVE, S_ALIVE = [True, True, True, True, True, False], [False, True, True, True, True, True]     # both alive: seeds 2 to 5
R_ACCOUNT = {"omega": [0.050, 0.060, 0.070, 0.080, 0.065, 0.090], "loop_share": [0.10, 0.20, 0.30, 0.25, 0.15, 0.00],
             "capture": [0.5, 0.6, 0.2, 0.7, 0.8, 0.0], "stock": [700.0, 710.0, 720.0, 730.0, 740.0, 750.0]}
S_ACCOUNT = {"omega": [0.040, 0.055, 0.080, 0.060, 0.070, 0.050], "loop_share": [0.05, 0.10, 0.25, 0.10, 0.20, 0.40],
             "capture": [0.0, 0.5, 0.4, 0.3, 0.9, 0.3], "stock": [600.0, 610.0, 620.0, 630.0, 640.0, 650.0]}


def _account_rows(arm, alive, acc, seeds=tuple(700501 + i for i in range(6))):
    return [_account_row(arm, s, a, **{k: v[i] for k, v in acc.items()}) for i, (s, a) in enumerate(zip(seeds, alive))]


def test_the_account_block_of_the_report_is_worked_by_hand(tmp_path, capsys):
    n_acc = {"omega": [0.1] * 6, "loop_share": [0.0] * 6, "capture": [0.0] * 6, "stock": [500.0] * 6}          # N: no loop alive anywhere
    rows = _account_rows("R", R_ALIVE, R_ACCOUNT) + _account_rows("S", S_ALIVE, S_ACCOUNT) + _account_rows("N", [False] * 6, n_acc)
    result = fp.primary_report(_account_file(tmp_path, rows))
    text = capsys.readouterr().out
    acc = result["account"]
    assert "entropy account (per tick over ticks 300..599" in text and acc["from"] == 300
    # the means of each arm are over every seed
    assert acc["means"]["R"]["omega"] == pytest.approx(0.415 / 6) and acc["means"]["S"]["omega"] == pytest.approx(0.355 / 6)
    assert acc["means"]["R"]["stock"] == pytest.approx(725.0) and acc["means"]["S"]["stock"] == pytest.approx(625.0)
    assert acc["means"]["R"]["loop_share"] == pytest.approx(1.0 / 6) and acc["means"]["S"]["capture"] == pytest.approx(2.4 / 6)
    line_r = next(ln for ln in text.splitlines() if ln.startswith("  R   ") and "0.06917" in ln)
    line_s = next(ln for ln in text.splitlines() if ln.startswith("  S   ") and "0.05917" in ln)
    assert "725.00" in line_r and "625.00" in line_s and "  6  " in line_r
    # the substrate's circulation is read once (it is the same in every arm)
    assert "30.00 quanta freed per tick from a stock of 450.0, omega_bound 0.06667, tau_bound 15.00 ticks; mean form level 0.700; 1.00% of the influx" in text
    # the contrasts are R minus S over the seeds with a loop alive at T in both arms (seeds 2 to 5), whatever the others did
    both = [1, 2, 3, 4]
    for key in ("omega", "loop_share", "capture"):
        d = [R_ACCOUNT[key][i] - S_ACCOUNT[key][i] for i in both]
        line = next(ln for ln in text.splitlines() if ln.startswith("  R minus S, %-10s" % key))
        se = fp.np.std(d, ddof=1) / 2.0
        assert "over   4 seeds with a loop alive at T in both" in line
        assert "mean %+.5f (SE %.5f)" % (sum(d) / 4, se) in line
        assert "higher in %d, lower in %d" % (sum(x > 0 for x in d), sum(x < 0 for x in d)) in line
        assert "p = %.4g" % _enumerated_p(d, "two-sided") in line
        t = acc["contrasts"][("R", "S", key)]
        assert t["n"] == 4 and t["mean"] == pytest.approx(sum(d) / 4) and t["p"] == pytest.approx(_enumerated_p(d, "two-sided"))
    assert not any(ln.startswith("  R minus N") for ln in text.splitlines())                             # R has more supply than N: not contrasted here
    assert not any(ln.startswith("  R minus P") for ln in text.splitlines())                             # and there is no P in this file


def test_the_account_block_takes_the_pair_with_p_and_leaves_out_an_arm_without_an_account_or_with_no_seed_alive_in_both(tmp_path, capsys):
    p_acc = {"omega": [0.045] * 6, "loop_share": [0.2] * 6, "capture": [0.4] * 6, "stock": [800.0] * 6}
    rows = _account_rows("R", R_ALIVE, R_ACCOUNT) + _account_rows("S", S_ALIVE, S_ACCOUNT) + _account_rows("P", [True] * 6, p_acc)
    n_rows = _account_rows("N", [False] * 6, {"omega": [0.1] * 6, "loop_share": [0.0] * 6, "capture": [0.0] * 6, "stock": [500.0] * 6})
    for r in n_rows[:1]:
        del r["account"]                                                                                  # one N run without an account: N is left out
    result = fp.primary_report(_account_file(tmp_path, rows + n_rows))
    text = capsys.readouterr().out
    assert set(result["account"]["means"]) == {"R", "S", "P"} and ("R", "P", "omega") in result["account"]["contrasts"]
    d = [R_ACCOUNT["omega"][i] - 0.045 for i in range(5)]                                                 # R is alive in seeds 1 to 5, P in all six
    line = next(ln for ln in text.splitlines() if ln.startswith("  R minus P, omega"))
    assert "over   5 seeds" in line and "mean %+.5f" % (sum(d) / 5) in line and "p = %.4g" % _enumerated_p(d, "two-sided") in line


def test_the_account_block_says_so_when_a_file_has_no_account_and_leaves_the_rest_of_the_report_alone(tmp_path, capsys):
    rows = _account_rows("R", R_ALIVE, R_ACCOUNT) + _account_rows("S", S_ALIVE, S_ACCOUNT)
    for r in rows:
        del r["account"]
    result = fp.primary_report(_account_file(tmp_path, rows, fmt=3))
    text = capsys.readouterr().out
    assert result["account"] is None and "entropy account: not recorded in this file (written before format 4" in text
    assert "P2  R minus S on lifetime" in text and "viability index" in text and "G5 gate" in text
    # the column an old file lacks is not made up: the contrast of two arms that were both alive too few times is not tested either
    few = _account_rows("R", [True, False, False, False, False, False], R_ACCOUNT) + _account_rows("S", [True, False, False, False, False, False], S_ACCOUNT)
    result = fp.primary_report(_account_file(tmp_path, few, name="few.json"))
    text = capsys.readouterr().out
    assert "R minus S, omega      over   1 seeds with a loop alive at T in both: too few to test" in text and result["account"]["contrasts"] == {}
