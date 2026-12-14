"""Check every phase certificate with an independent endpoint event sweep."""

import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as Q
import gzip
from itertools import accumulate
import json
from math import ceil

from run_cadence import HERE, bind, encode, frozen, latency, read, require


class Curve:
    def __init__(self, samples):
        times, self.voltage, self.current = zip(*samples)
        self.times = tuple(t - times[0] for t in times)
        self.segments = sorted((min(v, w), i) for i, (v, w) in enumerate(zip(self.voltage, self.voltage[1:])))
        self.areas = tuple(accumulate((self.area(i, self.times[i + 1]) for i in range(len(times) - 1)), initial=Q(0)))

    def area(self, i, end):
        duration = end - self.times[i]
        if duration == 0:
            return Q(0)
        fraction = duration / (self.times[i + 1] - self.times[i])
        v, c = self.voltage[i], self.current[i]
        dv = (self.voltage[i + 1] - v) * fraction
        dc = (self.current[i + 1] - c) * fraction
        # Simpson integration is exact for the product of two affine channels.
        return duration * (v*c + 4*(v + dv/2)*(c + dc/2) + (v + dv)*(c + dc)) / 21600

    def work(self, time):
        i = bisect_right(self.times, time) - 1
        return self.areas[i] + self.area(i, time)

    def passing_pieces(self, deadline, level):
        for minimum, i in self.segments:
            if minimum > level:
                break
            a, b = self.times[i:i + 2]
            if a > deadline:
                continue
            u, v = self.voltage[i:i + 2]
            if u > level:
                a = (a*(level-v) + b*(u-level)) / (u-v)
            elif v > level:
                b = (a*(v-level) + b*(level-u)) / (v-u)
            if a <= deadline:
                yield a, min(b, deadline)

    def first(self, level):
        return min((a for a, _ in self.passing_pieces(self.times[-1], level)), default=None)

    def last_period_code(self, start, end, bias, scale):
        def value_at(t):
            i = bisect_right(self.times, t) - 1
            if self.times[i] == t:
                return self.voltage[i]
            a, b = self.times[i:i + 2]
            return (self.voltage[i]*(b-t) + self.voltage[i + 1]*(t-a)) / (b-a)

        interior = self.voltage[bisect_right(self.times, start):bisect_right(self.times, end)]
        return ceil(scale * (max(value_at(start), value_at(end), *interior) + bias))


def source_curves():
    rows = defaultdict(list)
    with gzip.open(latency.base.RAW, "rt", newline="", encoding="ascii") as original:
        source = csv.reader(original, strict=True)
        require(next(source) == ["workbook", "step_s", "voltage_v", "current_a", "surface_c"], "raw channel header")
        for name, t, v, c, _ in source:
            rows[name].append((Q(Decimal(t)), Q(Decimal(v)), -Q(Decimal(c))))
    return {name: Curve(samples) for name, samples in rows.items()}, sum(map(len, rows.values()))


def covers(pieces, period):
    events = defaultdict(int)
    for start, stop in pieces:
        if stop - start >= period:
            return True
        cycle = start // period
        left, right = start - cycle*period, stop - cycle*period
        events[left] += 1
        events[min(right, period)] -= 1
        if right > period:
            events[Q(0)] += 1
            events[right-period] -= 1
    active, previous = 0, Q(0)
    events[period] += 0
    for time, delta in sorted(events.items()):
        if time > previous and active == 0:
            return False
        active += delta
        previous = time
    return True


def check_phase(curve, deadline, period, bias, scale, continuous, case):
    gap = Q(case["fail_phase_s"])
    require(0 <= gap < period, "valid stored failure phase")
    code = case["minimum_mV"]
    if deadline < period:
        require(code is None and case["last_period_mV"] is None and gap > deadline, "no reading before the deadline")
        require(case["fails_continuous_common"] is True, "continuous reference misses when there is no read")
        return
    require(type(code) is int, "positive-length deadline gets a minimum")
    valid = list(curve.passing_pieces(deadline, Q(code, scale) - bias))
    prior = list(curve.passing_pieces(deadline, Q(code - 1, scale) - bias))
    require(covers(valid, period), "endpoint sweep covers every phase at the claimed guard")
    require(all(max(0, ceil((a-gap)/period)) > (b-gap)//period for a, b in prior),
            "stored predecessor phase gives no qualifying sample index")
    require(case["last_period_mV"] == curve.last_period_code(deadline - period, deadline, bias, scale),
            "separate last-period guard")
    control = covers(curve.passing_pieces(deadline, Q(continuous, scale) - bias), period)
    require(case["fails_continuous_common"] is (not control), "continuous reference phase check")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    pin = parser.parse_args().freeze_sha256
    plan = read(HERE / "protocol.json")
    frozen(plan, pin)
    inherited, earlier = bind(plan)
    marker = read(HERE / "results/first-attempt.json")
    require(marker == {"exclusive": True, "freeze_sha256": pin}, "same exclusive attempt")
    result = read(HERE / "results/study.json")
    require(result["study"] == plan["version"] and result["freeze_sha256"] == pin, "bound sampled report")
    curves, samples = source_curves()
    require(samples == inherited["cohort"]["raw_samples"], "complete projection rows")
    floor, bias = Q(inherited["floor_V"]), Q(inherited["readout_bias_halfwidth_V"])
    scale = inherited["threshold_codes_per_V"]
    openings = {}
    for name, curve in curves.items():
        opening = curve.voltage[0]
        touch = curve.first(floor)
        card = {"opening_voltage_V": opening}
        if opening < floor:
            card["state"] = "already_below_floor"
        elif touch is None:
            card["state"] = "right_censored"
        else:
            card.update(state="in_domain_touch", first_touch_s=touch, ideal_work_Wh=curve.work(touch))
        openings[name] = card
    require(encode(openings) == encode(result["raw_openings"]) == encode(earlier["raw_openings"]),
            "raw opening states, touch times and Simpson reference work")
    for key, state in (("eligible", "in_domain_touch"), ("opening_failures", "already_below_floor"),
                       ("right_censored", "right_censored")):
        require(result[key] == sorted(name for name, row in openings.items() if row["state"] == state), "full opening partition")
    eligible = result["eligible"]
    checked = no_read = work_checks = 0
    matrix = result["by_delay_then_period"]
    require(set(matrix) == set(plan["delay_s"]), "complete delay grid")
    for d, periods in matrix.items():
        delay = Q(d)
        reference = earlier["by_delay_s"][d]["common_on_in_domain_subset"]
        continuous = reference["threshold_mV"]
        require(set(periods) == set(plan["period_s"]), "complete period grid")
        for p, row in periods.items():
            period = Q(p)
            cases = row["cases"]
            require(row["continuous_common_mV"] == continuous and set(cases) == set(eligible),
                    "paired cohort and comparator")
            for name in eligible:
                deadline = openings[name]["first_touch_s"] - delay
                check_phase(curves[name], deadline, period, bias, scale, continuous, cases[name])
                checked += 1
            absent = sorted(name for name in eligible if openings[name]["first_touch_s"] - delay < period)
            no_read += len(absent)
            require(absent == row["no_read_phases"] and row["fails_continuous_common"] ==
                    sorted(name for name in eligible if cases[name]["fails_continuous_common"]), "pooled phase exclusions")
            if absent:
                require(row["common_minimum_mV"] is None and row["common_last_period_mV"] is None, "no common threshold")
                continue
            code = max(case["minimum_mV"] for case in cases.values())
            require(code == row["common_minimum_mV"] and row["common_last_period_mV"] ==
                    max(case["last_period_mV"] for case in cases.values()), "minimum common guard and last-period control")
            require(row["binding_traces"] == sorted(name for name in eligible if cases[name]["minimum_mV"] == code),
                    "all binding traces")
            losses = []
            for name in eligible:
                curve = curves[name]
                earliest = curve.first(Q(code, scale) + bias) + delay
                loss = (openings[name]["ideal_work_Wh"] - curve.work(earliest))*1_000_000
                require(round(loss) == cases[name]["worst_phase_loss_uWh"], "independently integrated work sacrifice")
                losses.append(loss)
                work_checks += 1
            require(row["mean_worst_phase_loss_uWh"] == round(sum(losses)/len(losses)) and
                    row["continuous_mean_early_loss_uWh"] == reference["mean_foregone_uWh"], "paired mean work")
    print(json.dumps({"status": "PASS", "phase_cases": checked, "no_read_cases": no_read,
                      "work_checks": work_checks, "raw_samples": samples}))


if __name__ == "__main__":
    main()
