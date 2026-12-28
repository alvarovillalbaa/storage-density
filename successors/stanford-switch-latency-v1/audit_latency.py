"""Verify archived latency cases using a direct chord scan and Decimal integration."""

import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext
import gzip
import json

from run_latency import HERE, RAW, bind, digest, frozen, read, require, roster


TOLERANCE = D("1e-45")


def match(saved, expected, explanation):
    num, _, den = saved.partition("/")
    actual = D(num) / D(den) if den else D(num)
    require(abs(actual - expected) < TOLERANCE, explanation)


def integrate(a, b, v, w, i, j):
    dv, di = w - v, j - i
    return (b - a) * (v * i + (v * di + i * dv) / 2 + dv * di / 3) / 3600


class Chords:
    def __init__(self, records):
        origin = records[0][0]
        self.points = [(t - origin, v, i) for t, v, i in records]
        self.time = [t for t, _, _ in self.points]
        self.prefix = [D(0)]
        for (a, v, i), (b, w, j) in zip(self.points, self.points[1:]):
            self.prefix.append(self.prefix[-1] + integrate(a, b, v, w, i, j))

    def latch(self, level):
        if self.points[0][1] <= level:
            return D(0)
        for (a, before, _), (b, after, _) in zip(self.points, self.points[1:]):
            if after <= level:
                return b - (b - a) * (level - after) / (before - after)
        return None

    def work(self, when):
        j = bisect_right(self.time, when) - 1
        a, v, i = self.points[j]
        if when == a:
            return self.prefix[j]
        b, w, last = self.points[j + 1]
        f = (when - a) / (b - a)
        return self.prefix[j] + integrate(a, when, v, v + f * (w - v), i, i + f * (last - i))


def audit(result, plan, pin):
    require((result["study"], result["freeze_sha256"]) == (plan["version"], pin), "bound study and freeze")
    bias, floor = D(plan["readout_bias_halfwidth_V"]), D(plan["floor_V"])
    scale = D(plan["threshold_codes_per_V"])
    groups = roster(plan)
    raw = defaultdict(list)
    with gzip.open(RAW, "rt", encoding="ascii", newline="") as file:
        for row in csv.DictReader(file):
            raw[row["workbook"]].append((D(row["step_s"]), D(row["voltage_v"]), -D(row["current_a"])))
    require(raw.keys() == groups.keys() == result["baseline"].keys() and
            sum(map(len, raw.values())) == plan["cohort"]["raw_samples"], "whole raw cohort")
    require(result["by_delay_s"].keys() == set(plan["delay_s"]) and
            result["by_additional_guard_mV"].keys() == set(map(str, plan["fixed_additional_guard_mV"])), "registered delay and guard grid")
    touches = {}
    traces = {name: Chords(points) for name, points in raw.items()}
    for name, trace in traces.items():
        touch = trace.latch(floor)
        require(touch is not None and trace.points[0][1] >= floor, "observed in-domain floor")
        touches[name] = (touch, trace.work(touch))
        entry = result["baseline"][name]
        match(entry["first_touch_s"], touch, "first true touch")
        match(entry["ideal_work_Wh"], touches[name][1], "terminal work to first true touch")

    corner_checks = predecessor_rejections = unsupported = 0
    for label, row in result["by_delay_s"].items():
        delay = D(label)
        cases = row["cases"]
        require(cases.keys() == traces.keys(), "complete delay cohort")
        shared = row["common_threshold_mV"]
        impossible = sorted(n for n, (touch, _) in touches.items() if touch + TOLERANCE < delay)
        require(row["too_late_even_at_opening"] == impossible and (shared is None) == bool(impossible), "time-zero feasibility")
        local_codes = {}
        work = {}
        for name, entry in cases.items():
            trace = traces[name]
            touch, ideal = touches[name]
            match(entry["deadline_s"], touch - delay, "complete-by deadline")
            local = entry["minimum_threshold_mV"]
            if name in impossible:
                require(local is None, "time-zero command also fails")
                unsupported += 1
                continue
            require(type(local) is int, "integer millivolt local threshold")
            local_codes[name] = local
            before = trace.latch(D(local - 1) / scale - bias)
            require(before is None or before + delay > touch + TOLERANCE, "one less millivolt misses independently")
            predecessor_rejections += 1
            alternatives = {"local_guard": local}
            if shared is not None:
                alternatives["common_guard"] = shared
            delivered = {}
            for guard, threshold in alternatives.items():
                true_threshold = D(threshold) / scale
                early, late = (trace.latch(true_threshold + b) for b in (bias, -bias))
                require(early is not None and late is not None and early <= late and late + delay <= touch + TOLERANCE,
                        "both extreme offsets hit the deadline")
                card = entry[guard]
                match(card["earliest_complete_s"], early + delay, "earliest complete")
                match(card["latest_complete_s"], late + delay, "latest complete")
                delivered[guard] = trace.work(min(early + delay, touch))
                match(card["earliest_work_Wh"], delivered[guard], "quadratic power integral")
                corner_checks += 2
            if shared is None:
                require(entry["common_guard"] is None, "no common threshold")
                continue
            work[name] = (ideal - delivered["common_guard"], delivered["local_guard"] - delivered["common_guard"])
        if shared is not None:
            require(shared == max(local_codes.values()) and row["binding_traces"] == sorted(n for n, c in local_codes.items() if c == shared)
                    and row["common_increment_above_bias_mV"] == shared - (floor + bias) * scale, "sharp common threshold and attaining traces")
            common, increment = (round(sum(x) * 1_000_000 / len(work)) for x in zip(*work.values(), strict=True))
            require((common, increment) == (row["mean_common_foregone_uWh"], row["mean_incremental_common_uWh"]), "pooled work differences")
            expected = {}
            for group in sorted(set(groups.values())):
                names = [n for n, g in groups.items() if g == group]
                expected[group] = {"group_minimum_threshold_mV": max(local_codes[n] for n in names),
                                   "mean_incremental_common_uWh": round(sum(work[n][1] for n in names) * 1_000_000 / len(names))}
            require(row["by_model_condition"] == expected, "stratified work and thresholds")

    fixed_checks = 0
    for margin, entry in result["by_additional_guard_mV"].items():
        code = (floor + bias) * scale + D(margin)
        require(entry["threshold_mV"] == code and entry["by_trace_supported_delay_s"].keys() == traces.keys(), "fixed guard roster")
        allowed = {}
        for name, trace in traces.items():
            allowed[name] = touches[name][0] - trace.latch(code / scale - bias)
            match(entry["by_trace_supported_delay_s"][name], allowed[name], "inverse delay budget")
            fixed_checks += 1
        least = min(allowed.values())
        match(entry["supported_delay_s"], least, "common inverse delay")
        require(entry["binding_traces"] == sorted(n for n, d in allowed.items() if abs(d - least) < TOLERANCE), "inverse binding profiles")
    return {"delay_cells": sum(len(r["cases"]) for r in result["by_delay_s"].values()),
            "misses_even_at_opening": unsupported, "bias_endpoint_checks": corner_checks,
            "predecessor_rejections": predecessor_rejections, "inverse_per_trace_checks": fixed_checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    frozen(plan, args.freeze_sha256)
    bind(plan)
    path = HERE / "results/study.json"
    marker = path.with_name("first-attempt.json")
    require(read(marker) == {"exclusive": True, "freeze_sha256": args.freeze_sha256}, "pinned first-attempt marker")
    with localcontext() as context:
        context.prec = 72
        stats = audit(read(path), plan, args.freeze_sha256)
    print(json.dumps({"status": "PASS", "study_sha256": digest(path), **stats}))


if __name__ == "__main__":
    main()
