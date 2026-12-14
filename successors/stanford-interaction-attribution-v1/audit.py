"""Independently reconstruct the study from the published discharge extract."""

from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from decimal import Decimal as D, localcontext
import gzip
from itertools import groupby, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.with_name("stanford-discharge-energy-v1") / "step5.csv.gz"
PARENT = HERE.with_name("stanford-temperature-rate-v1") / "results/study.json"
TOLERANCE = D("1e-53")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def decimal(value):
    n, _, d = str(value).partition("/")
    return D(n) / D(d or 1)


def agrees(expected, value):
    require(abs(decimal(expected) - value) <= TOLERANCE, "independent decimal reconstruction")


class SampledDischarge:
    def __init__(self, rows):
        self.q, self.w = [D(0)], [D(0)]
        self.v = []
        previous = None
        for item in rows:
            t, v, current = map(D, (item["step_s"], item["voltage_v"], item["current_a"]))
            self.v.append(v)
            if previous is not None:
                old_t, old_v, old_current = previous
                step = (old_t - t) * (current + old_current) / 7200
                self.q.append(self.q[-1] + step)
                self.w.append(self.w[-1] + step * (old_v + v) / 2)
            previous = t, v, current

    def hit(self, voltage):
        for j, value in enumerate(self.v):
            if value <= voltage:
                if j == 0:
                    return self.q[0], self.w[0]
                portion = (voltage - self.v[j - 1]) / (value - self.v[j - 1])
                extracted = portion * (self.q[j] - self.q[j - 1])
                return self.q[j - 1] + extracted, self.w[j - 1] + extracted * (voltage + self.v[j - 1]) / 2
        return None

    def work(self, charge):
        i = bisect_right(self.q, charge) - 1
        if abs(charge - self.q[i]) <= TOLERANCE:
            return self.w[i]
        slope = (self.v[i + 1] - self.v[i]) / (self.q[i + 1] - self.q[i])
        delta = charge - self.q[i]
        return self.w[i] + self.v[i] * delta + slope * delta**2 / 2


def work_deficit(corners):
    r, c, f, t = [end[1] for end in corners]
    return c / r * f - t


def ordering_ratio(corners):
    a, b, c, d = corners
    ar, br, cr, dr = [end[0]**2 / end[1] for end in (a, b, c, d)]
    return br / ar * (cr / dr)


def check_prefix(profiles, stops, record):
    if None in stops:
        require(record["status"] == "right_censored", "censored common charge")
        return 0
    prefix = min(q for q, _ in stops)
    if not prefix:
        require(record["status"] == "zero_stop", "zero common charge")
        return 0
    work = [profile.work(prefix) for profile in profiles]
    agrees(record["shared_Ah"], prefix)
    for value, expected in zip(work, record["means_V"], strict=True):
        agrees(expected, value / prefix)
    agrees(record["predicted_minus_observed_V"], work_deficit([(prefix, e) for e in work]) / prefix)
    return 1


def inspect_role(profiles, trace, predecessor, cutoff, offset):
    stops = [profile.hit(cutoff) for profile in profiles]
    for (q, w), original in zip(stops, predecessor["source_corners"], strict=True):
        agrees(original["stop_Ah"], q)
        agrees(original["energy_Wh"], w)
    point = trace["attribution"]
    counts = Counter(nominal_endpoints=len(stops))
    if all(q > 0 for q, _ in stops):
        (r, _), (c, _), (f, _), (q, w) = stops
        p = c / r * f
        prediction = work_deficit(stops) + w
        u, v = w / q, prediction / p
        # Replace the observed factors in the two possible orders.
        reach = ((p * u - w) + (prediction - q * v)) / 2
        voltage = ((q * v - w) + (prediction - p * u)) / 2
        for name, value in (("reach_Wh", reach), ("voltage_Wh", voltage), ("error_Wh", prediction - w)):
            agrees(point[name], value)
        require(point["reach_dominates"] == (reach > abs(voltage)), "signed nominal ordering")
        counts["positive_stop_decompositions"] += 1
    else:
        require(point["status"] == "zero_stop", "mean undefined at zero charge")

    grid = [-offset, -offset / 2, D(0), offset / 2, offset]
    possible = [[p.hit(cutoff + delta) for delta in grid] for p in profiles]
    low_and_high = [(stops[0], stops[-1]) for stops in possible]
    record = trace["offset_attribution"]
    if all(end is not None for pair in low_and_high for end in pair):
        energies = [work_deficit(group) for group in product(*low_and_high)]
        for expected, value in zip(trace["energy_error_Wh_box"], (min(energies), max(energies)), strict=True):
            agrees(expected, value)
        counts["offset_energy_vertices"] += len(energies)
    if record["status"] == "bounded":
        left, right = map(decimal, record["reach_to_voltage_ordering_ratio_box"])
        vertices = [ordering_ratio(group) for group in product(*low_and_high)]
        if set(record["voltage_bound_methods"]) == {"monotone_mean"}:
            agrees(left, min(vertices))
            agrees(right, max(vertices))
            for profile, (end_hi, end_lo) in zip(profiles, low_and_high, strict=True):
                charge_hi, energy_hi = end_hi
                charge_lo, energy_lo = end_lo
                require(charge_hi * (cutoff + offset) - energy_hi <= TOLERANCE, "start derivative certificate")
                require(charge_lo * (cutoff - offset) - energy_lo <= TOLERANCE, "end derivative certificate")
                a, b = bisect_right(profile.q, charge_hi), bisect_left(profile.q, charge_lo)
                for j in range(a, b):
                    require(profile.q[j] * profile.v[j] - profile.w[j] <= TOLERANCE,
                            "independent interior derivative certificate")
                    counts["offset_interior_knots_certified"] += 1
            counts["attained_ratio_intervals"] += 1
        for corner_set in product(*possible):
            ratio = ordering_ratio(corner_set)
            require(left - TOLERANCE <= ratio <= right + TOLERANCE, "interior offset ratio in enclosure")
            dominates = ratio > 1 and work_deficit(corner_set) > 0
            require(not record["charge_dominance_certified"] or dominates, "claimed dominance holds")
            require(not record["charge_dominance_excluded"] or not dominates, "excluded dominance stays absent")
            counts["offset_grid_realizations"] += 1
    else:
        expected = "right_censored" if any(None in pair for pair in low_and_high) else "zero_stop"
        require(record["status"] == expected, "offset range eligibility")
    counts["matched_charge_checks"] += check_prefix(profiles, stops, trace["matched_nominal"])
    counts["matched_charge_checks"] += check_prefix(profiles, [p[-1] for p in possible], trace["matched_offset_common"])
    return counts


def confirm():
    result = json.loads((HERE / "results/study.json").read_bytes())
    parent = json.loads(PARENT.read_bytes())["cutoffs_V"]
    plan = json.loads((HERE / "protocol.json").read_bytes())
    profiles = {}
    with gzip.open(SOURCE, "rt", encoding="ascii", newline="") as src:
        for name, rows in groupby(csv.DictReader(src), key=lambda row: row["workbook"]):
            model, cell, rate, ambient = name.removesuffix("degC.xlsx").split("_")
            key = model, int(cell[1:]), int(ambient), int(rate[:-1])
            require(key not in profiles, "unique archived workbook")
            profiles[key] = SampledDischarge(rows)
    counts = Counter(traces=len(profiles), source_samples=sum(len(p.q) for p in profiles.values()))
    require((counts["traces"], counts["source_samples"]) == (72, 154170), "all archived discharge rows")
    for cutoff, report in result["cutoffs_V"].items():
        originals = {(r["model"], r["cell"]): r for r in parent[cutoff]["rows"]}
        seen = set()
        for record in report["rows"]:
            key = record["model"], record["cell"]
            require(key not in seen, "no duplicate cell result")
            seen.add(key)
            curves = [profiles[(*key, t, r)] for t, r in ((25, 1), (5, 1), (25, 3), (5, 3))]
            counts.update(inspect_role(curves, record, originals[key], D(cutoff), D(plan["offset_V"])))
        require(seen == set(originals), "all cell results present")
    return {"status": "PASS", **counts}


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 68
        print(json.dumps(confirm(), sort_keys=True))
