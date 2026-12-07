"""Does the third version's primary run at the SR-1 setting reproduce the second version's runs?  (development only; a check, not a result)

The forks of a run use streams of their own, so everything a run records except its viability fields must be identical to the second
version's dev/primary.json, row for row, and so must the share of undisturbed forks that persist (vi_base). Only the viability index
and its profile may differ (the strengths changed).

Run from the folder flow1:   python3 dev/extras/verify_against_second_version.py [dev/primary.json dev/primary_p2_setting.json]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import flow1_probe as fp                      # noqa: E402

VIABILITY = {"vi", "vi_profile", "vi_breadth"}                    # vi_base is the undisturbed fork: it must not change


def main(old_path, new_path):
    old, new = fp.load(old_path), fp.load(new_path)
    key = lambda r: (r["arm"], r["seed"])                          # noqa: E731
    a, b = {key(r): r for r in old["rows"]}, {key(r): r for r in new["rows"]}
    assert set(a) == set(b), "different rows"
    bad = []
    changed_vi = 0
    for k in sorted(a):
        ra, rb = a[k], b[k]
        assert set(ra) == set(rb), (k, set(ra) ^ set(rb))
        for field in ra:
            if field in VIABILITY:
                changed_vi += int(ra[field] != rb[field])
            elif ra[field] != rb[field]:
                bad.append((k, field, ra[field], rb[field]))
    print("%d rows compared (%d arms x %d seeds)" % (len(a), len({k[0] for k in a}), len({k[1] for k in a})))
    print("fields that differ outside the viability index and its profile: %d" % len(bad))
    for x in bad[:10]:
        print("   ", x)
    print("viability fields that differ (expected, the strengths changed): %d of %d" % (changed_vi, 3 * len(a)))
    print("old fork meta %r, new fork meta %r" % (old["meta"]["fork"], new["meta"]["fork"]))
    return 1 if bad else 0


if __name__ == "__main__":
    args = sys.argv[1:3] or [os.path.join(ROOT, "dev", "primary.json"), os.path.join(ROOT, "dev", "primary_p2_setting.json")]
    sys.exit(main(*args))
