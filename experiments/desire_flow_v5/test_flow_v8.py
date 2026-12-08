"""Port check (not a registered test): the substrate step must reproduce DynamicNumogramProcess.step exactly
when the route score uses the runtime's memory bias. Run: python3 test_flow_v8.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "p316"))
from DynamicNumogram import DynamicNumogramProcess  # noqa: E402
from flow_v8 import Substrate  # noqa: E402


def main(steps=2000):
    ref = DynamicNumogramProcess(current_zone=0)
    sub = Substrate()
    for k in range(steps):
        r = ref.step(None)
        tgt, _ = sub.step(None, transfer=True, score_bias="memory")
        assert tgt == r["to_zone"], (k, tgt, r["to_zone"])
        assert sub.cur == ref.current_zone
        for i in range(10):
            assert abs(sub.zones[i]["activation"] - ref.zones[i]["activation"]) < 1e-12, (k, i)
            assert abs(sub.zones[i]["phaseAngle"] - ref.zones[i]["phaseAngle"]) < 1e-12, (k, i)
        for g1, g2 in zip(sub.gates, ref.gates):
            assert abs(g1["permeability"] - g2["permeability"]) < 1e-12, (k, g1["id"])
    print(f"port check OK: {steps} steps match DynamicNumogramProcess (zones, phases, gate permeabilities, targets)")


if __name__ == "__main__":
    main()
