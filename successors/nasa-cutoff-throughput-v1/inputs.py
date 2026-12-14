"""Reuse the pinned NASA reader and build two-feature timing envelopes."""

from bisect import bisect_left
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from math import isclose, isfinite
from pathlib import Path
import sys

from geometry import Line, Timing, envelope

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SCALAR = HERE.parent / "nasa-cutoff-gain-window-v1"


def setup(plan):
    sys.path.insert(0, str(SCALAR))
    try:
        spec = spec_from_file_location("cutoff_scalar_study", SCALAR / "experiment.py")
        inherited = module_from_spec(spec)
        spec.loader.exec_module(inherited)
    finally:
        sys.path.remove(str(SCALAR))
    path = OWNER / "docs/results/2026/11-25/nasa-cutoff-gain-window-verification.json"
    inherited.require(inherited.digest(path) == plan["scalar_receipt_sha256"], "pinned scalar receipt")
    receipt = inherited.load(path)
    inherited.require(receipt["status"] == "PASS" and receipt["discharges"] == 388, "accepted scalar cohort")
    for name, digest in receipt["files_sha256"].items():
        inherited.require(inherited.digest(OWNER / name) == digest, f"unchanged scalar file {name}")
    original = inherited.load(SCALAR / "protocol.json")
    assert all(plan[key] == original[key] for key in ("threshold_V", "half_window_s"))
    source = inherited.load_source(original)
    old = inherited.load(SCALAR / "results/study.json")
    assert plan["model"] in source[5] and old["status"] == "PASS"
    return inherited, original, source, old


def discharge_ah(time, current):
    positive = [max(Q(0), Q(x)) for x in current]
    charge = Q(0)
    result = [charge]
    for i in range(1, len(time)):
        charge += (positive[i - 1] + positive[i]) * (time[i] - time[i - 1]) / 7200
        result.append(charge)
    return result


def records(plan, bundle, independent=False):
    inherited, original, source, old = bundle
    parent, _, thermal, settings, identity, models, previous, calibration = source
    historical = inherited.reopen(thermal, settings, identity, independent)
    holdout = inherited.holdout
    later = holdout.read_holdout(parent, thermal, identity, independent)
    electrical = holdout.kernels()
    cutoff = Q(float(plan["threshold_V"]))
    name = plan["model"]
    for label, cells in original["cohorts"].items():
        for cell in cells:
            if cell in later:
                raw, reference = later[cell]["rows"], previous["cells"][cell]["records"]
            else:
                raw, reference = historical[cell], calibration["records"][cell]
            for item, prior, old_window in zip(raw, reference, old["cohorts"][label][cell], strict=True):
                assert item["operation_index"] == prior["operation"] == old_window["operation"]
                if cell in later:
                    assert item["trace_sha256"] == prior["trace_sha256"]
                t = list(map(Q, item["t"]))
                v = list(map(Q, item["v"]))
                event = inherited.observed_crossing if independent else inherited.observed_stop
                stop = event(t, v, cutoff) if len(t) >= 2 else None
                status = "crossed"
                if len(t) < 2:
                    status = "insufficient_samples"
                elif stop is None:
                    status = "right_censored"
                elif stop == t[0]:
                    status = "at_or_below_initial"
                assert status == old_window["observed"]
                row = {"cohort": label, "cell": cell, "operation": item["operation_index"], "status": status}
                if status in ("crossed", "right_censored"):
                    values = holdout.predict(item, name, models[name], electrical)
                    assert len(values) == len(t) and values[0] == item["v"][0] and all(map(isfinite, values))
                    gap = v[0] - cutoff
                    drops = [(v[0] - Q(value)) / gap for value in values]
                    charge = [q * plan["throughput_scale_V_per_Ah"] / gap for q in discharge_ah(t, item["i"])]
                    row.update(time=t, stop=stop, drops=drops, charge=charge)
                    if stop is not None:
                        prev = prior["observed" if cell in later else "measured"]["elapsed_s"]
                        assert isclose(float(stop - t[0]), prev, abs_tol=1e-8, rel_tol=1e-8)
                        width = plan["half_window_s"]
                        row.update(start=max(t[0], stop - width), end=min(t[-1], stop + width))
                yield row


def interpolate(t, lines, value):
    i = bisect_left(t, value)
    if t[i] == value:
        return i, lines[i]
    ratio = (value - t[i - 1]) / (t[i] - t[i - 1])
    return i, Line(*(x + ratio * (y - x) for x, y in zip(lines[i - 1], lines[i], strict=True)))


def constraints(row):
    lines = [Line(d, q - d) for d, q in zip(row["drops"], row["charge"], strict=True)]
    if row["status"] == "right_censored":
        return envelope(lines)
    t = row["time"]
    k, left = interpolate(t, lines, row["start"])
    j, right = interpolate(t, lines, row["end"])
    return Timing(envelope(lines[:k]) if k else None, left, envelope([*lines[:j], right]))


def direct_status(row, arm):
    if row["status"] in ("at_or_below_initial", "insufficient_samples"):
        return row["status"]
    w, bound = arm["mixture"], arm["inverse_magnitude"]
    first = None
    if bound:
        previous = Q(0)
        for i, (drop, charge) in enumerate(zip(row["drops"], row["charge"], strict=True)):
            value = (1 - w) * drop + w * charge
            if value >= bound:
                t = row["time"]
                first = t[i - 1] + (t[i] - t[i - 1]) * (bound - previous) / (value - previous)
                break
            previous = value
    if row["status"] == "right_censored":
        return "false_stop" if first is not None else "both_censored"
    if first is None:
        return "measured_only"
    if row["start"] <= first <= row["end"]:
        return "timely"
    return "too_early" if first < row["stop"] else "too_late"
