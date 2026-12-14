"""Enclose the largest common cutoff meeting the chosen work retention."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import study
from audit import Slice

PARENT_PIN = "85357fd10a56fd24728e77c03ec0e4e8faa3f73a797edbdc8d4a80633fda3035"
PARENT_OUTCOME = "1598bfca5a5cf9e686960a7f9ed952d717d954ceddc286f09b53c1fba4a1b12d"
IDENTITY = "en02/hakadi-sodium-retention-floor/1.0.0"
TARGETS = (Q(4, 5), Q(9, 10))
LIMITS = Q(41, 20), Q(16, 5)
MODES = ("nominal", "guaranteed", "optimistic")
STEPS = 16


def marginal(t, level, delta, mode):
    if mode == "nominal":
        e = t.stop(level*study.SCALE)[1]
        return e/t.stop(2*study.SCALE)[1]
    a, b = t.stop_bounds(level*study.SCALE, delta*study.SCALE)[1]
    c, d = t.stop_bounds(2*study.SCALE, delta*study.SCALE)[1]
    return a/d if mode == "guaranteed" else b/c


def bracket(traces, target, delta, mode):
    def ratios(level):
        return [marginal(t, level, delta, mode) for t in traces]

    lo, hi = LIMITS
    study.require(min(ratios(lo)) >= target and min(ratios(hi)) < target, "bracket covers common retention boundary")
    for _ in range(STEPS):
        mid = (lo+hi)/2
        if min(ratios(mid)) >= target:
            lo = mid
        else:
            hi = mid
    return {"cutoff_V": (lo, hi), "lower_endpoint_ratios": ratios(lo), "upper_endpoint_ratios": ratios(hi)}


def compute(plan, rows, marker):
    data = study.points(plan, rows)
    scale = study.SCALE
    traces = [study.reconstruct([(t*(scale//1000), v*(scale//10000), i*(scale//10000))
                                 for t, v, i in data[r["name"]]]) for r in rows]
    delta = Q(plan["threshold_sensitivity_V"])
    return marker | {"rows": [{"retention": target, "forecasts": {mode: bracket(traces, target, delta, mode)
                          for mode in MODES}} for target in TARGETS]}


def independently_check(plan, rows, saved):
    data = study.points(plan, rows)
    traces = [Slice(data[r["name"]]) for r in rows]
    delta = Q(plan["threshold_sensitivity_V"])
    verified = 0
    for target, outcome in zip(TARGETS, saved["rows"], strict=True):
        study.require(Q(outcome["retention"]) == target, "registered retention")
        for mode in MODES:
            result = outcome["forecasts"][mode]
            lo, hi = map(Q, result["cutoff_V"])
            study.require(LIMITS[0] <= lo < hi <= LIMITS[1] and hi-lo == (LIMITS[1]-LIMITS[0])/2**STEPS,
                          "pinned boundary resolution")
            for level, expected, passing in ((lo, result["lower_endpoint_ratios"], True),
                                              (hi, result["upper_endpoint_ratios"], False)):
                work_ratios = []
                for t in traces:
                    if mode == "nominal":
                        work_ratios.append(t.crossing(level)[1]/t.crossing(Q(2))[1])
                    else:
                        a, b = t.envelope(level, delta)[1]
                        c, d = t.envelope(Q(2), delta)[1]
                        work_ratios.append(a/d if mode == "guaranteed" else b/c)
                study.require(list(map(Q, expected)) == work_ratios and (min(work_ratios) >= target) == passing,
                              "independently verified retention on certified threshold endpoints")
                verified += len(traces)
    return {"status": "PASS", "contact_ratios_verified": verified}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, rows, frozen = study.bind()
    study.recorded(study.admit(frozen, PARENT_PIN), PARENT_OUTCOME)
    seal, path = HERE/"freeze.json", HERE/"result.json"
    freeze = {"study": IDENTITY, "parent_freeze_sha256": PARENT_PIN, "parent_study_sha256": PARENT_OUTCOME,
              "files_sha256": {n: study.digest(HERE/n) for n in ("README.md", "floor.py")}}
    if args.action == "seal":
        study.claim(seal, freeze)
        print(study.digest(seal))
        return
    study.require(args.freeze_sha256 == study.digest(seal) and study.load(seal) == freeze, "pinned retention control")
    marker = {"study": IDENTITY, "freeze_sha256": args.freeze_sha256, "parent_study_sha256": PARENT_OUTCOME}
    if args.action == "capture":
        study.claim(HERE/"first-attempt.json", marker)
        study.claim(path, compute(plan, rows, marker))
        print(study.digest(path))
    else:
        saved = study.load(path)
        study.require(args.study_sha256 == study.digest(path) and all(saved[k] == v for k, v in marker.items()),
                      "pinned first retention result")
        sys.stdout.buffer.write(study.encoded(independently_check(plan, rows, saved) | {"result_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
