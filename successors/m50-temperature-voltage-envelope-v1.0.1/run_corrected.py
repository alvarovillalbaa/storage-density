"""Replay the frozen temperature comparison with materialized end axes."""

import argparse
from contextlib import contextmanager
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name("m50-temperature-voltage-envelope-v1")
sys.path.insert(0, str(PREVIOUS))
import run_temperature as original
import audit_temperature as independent
from run_temperature import claim, digest, encode, load, require

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_corrected.py", "tests/test_correction.py")


def points(profiles, cutoff, from_end, restricted):
    if not from_end:
        return original_points(profiles, cutoff, from_end, restricted)
    totals = [p[0].charge[-1] for p in profiles]
    low = max(n - q for n, q in zip(totals, cutoff, strict=True)) if restricted else Q(0)
    high = min(totals)
    require(0 <= low < high, "within all four end-aligned supports")
    axes = [tuple(total - q for q in p[0].charge) for total, p in zip(totals, profiles, strict=True)]
    grid = sorted({low, high} | {q for axis in axes for q in axis if low < q < high})
    result = []
    for q in grid:
        values = [tuple(p.at(total - q) for p in trace) for total, trace in zip(totals, profiles, strict=True)]
        v, t, chamber = zip(*values, strict=True)
        result.append((q, v, t, chamber))
    return result


original_points = original.points


@contextmanager
def adapted(module, **overrides):
    prior = {key: getattr(module, key) for key in overrides}
    for key, value in overrides.items():
        setattr(module, key, value)
    try:
        yield
    finally:
        for key, value in prior.items():
            setattr(module, key, value)


def bind():
    plan = load(HERE / "protocol.json")
    *inputs, ancestor = original.bind()
    original_marker = original.admit(ancestor, plan["original_freeze_sha256"])
    attempt = PREVIOUS / "results/first-attempt.json"
    failure = PREVIOUS / "results/capture-failure.json"
    require(digest(attempt) == plan["original_attempt_sha256"] and load(attempt) == original_marker
            and load(failure)["status"] == "FAILED_INHERITED_WINDOW_PARITY"
            and load(failure)["first_attempt_sha256"] == plan["original_attempt_sha256"],
            "same first attempt, failure and correction lineage")
    expected = {key: plan[key] for key in ("study", "original_freeze_sha256", "original_attempt_sha256")}
    expected.update({"failed_capture_sha256": digest(failure), "files_sha256": {p: digest(HERE / p) for p in FILES}})
    return *inputs, expected


def admit(expected, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == expected, "externally pinned corrected temperature-voltage method")
    return {"study": expected["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin,
            "externally pinned corrected temperature-voltage outcome")
    return load(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh temperature-voltage correction")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "audit":
        with adapted(independent, bind=lambda: (*inputs, freeze), admit=admit, recorded=recorded), adapted(
            sys, argv=[sys.argv[0], "--freeze-sha256", args.freeze_sha256, "--study-sha256", args.study_sha256]
        ):
            independent.main()
        return
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    with adapted(original, points=points):
        result = original.calculate(*inputs, marker)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        require(path.read_bytes() == encode(result), "byte-identical corrected temperature-voltage replay")
    print(digest(path))


if __name__ == "__main__":
    main()
