"""Rebuild exact trace work and verify the complete sign atlas by interval ratios."""

import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import groupby, pairwise
import json

from run import HERE, MODES, ROLES, bind, digest, encode, load, require


def energy_tape(rows, limits):
    samples = [(Q(r["step_s"]), Q(r["voltage_v"]), -Q(r["current_a"])) for r in rows]
    require(all(v > 0 and i > 0 for _, v, i in samples), "positive measured voltage and discharge current")
    levels = sorted(limits, reverse=True)
    energies = {}
    initial = samples[0][1]
    until = 0
    while until < len(levels) and Q(levels[until], 1000) >= initial:
        energies[levels[until]] = ("initial_at_or_below", Q(0), Q(0))
        until += 1
    charge = total = Q(0)
    for (t, v, i), (n, w, k) in pairwise(samples):
        require(t < n, "positive elapsed time")
        extracted = (n - t) * (i + k) / 7200
        while until < len(levels) and w <= (cutoff := Q(levels[until], 1000)):
            require(v > cutoff, "old threshold cannot reenter first-crossing scan")
            dq = extracted * (cutoff - v) / (w - v)
            energies[levels[until]] = ("crossed", charge + dq, total + dq * (v + cutoff) / 2)
            until += 1
        charge += extracted
        total += extracted * (v + w) / 2
    for mv in levels[until:]:
        energies[mv] = ("right_censored", None, None)
    return energies, len(samples)


def independent_read(projection, grid):
    curves = {}
    count = 0
    with gzip.open(projection, "rt", encoding="ascii", newline="") as stream:
        for book, group in groupby(csv.DictReader(stream), key=lambda row: row["workbook"]):
            model, cell, rate, ambient = book.removesuffix("degC.xlsx").split("_")
            label = (model, int(cell[1:]), int(ambient), int(rate[:-1]))
            require(label not in curves, "unique grouped source workbook")
            curves[label], read = energy_tape(group, grid)
            count += read
    return curves, count


def ratio(low, high):
    if None in (*low, *high) or low[0] <= 0:
        return None
    return low[2] * low[1] / high[0] - high[3], high[2] * high[1] / low[0] - low[3]


def independent_sign(curves, mv, offset):
    def box(at):
        return ratio([curve[k + 1] for curve, k in zip(curves, at, strict=True)],
                     [curve[k] for curve, k in zip(curves, at, strict=True)])

    low, high = mv - offset, mv + offset
    negative = box([low, high, high, low])
    positive = box([high, low, low, high])
    if negative is None or positive is None:
        return "unsupported"
    if negative[0] > 0:
        return "positive"
    if positive[1] < 0:
        return "negative"
    return "both_signs" if negative[1] < 0 < positive[0] else "unresolved"


def shared_sign(nominal, mv, radius):
    labels = [nominal[x] for x in range(mv - radius, mv + radius + 1)]
    if "unsupported" in labels:
        return "unsupported"
    if all(v == "negative" for v in labels):
        return "negative"
    if all(v == "positive" for v in labels):
        return "positive"
    inner = labels[1:-1]
    return "both_signs" if "positive" in inner and "negative" in inner else "unresolved"


def expand(spans, start, end):
    current = start
    values = {}
    for left, right, label in spans:
        require(left == current and right > left, "full ordered run coverage")
        values.update({x: label for x in range(left, right)})
        current = right
    require(current == end, "same cutoff range endpoint")
    return values


def check_groups(result, start, stop, offset, cells, extended):
    for label, data in result["cohort_positive_count_spans_mV"].items():
        members = [k for k in cells if label == "all" or k[0] == label]
        totals = {v: len([key for key in members if extended[key][v] == "positive"])
                  for v in range(start - offset, stop + offset)}
        scores = {m: expand(data[m], start, stop) for m in data}
        for v in range(start, stop):
            for mode in MODES:
                through = [key for key in members if cells[key][mode][v] == "positive"]
                require(scores[mode][v] == len(through), "cohort count at each cutoff and offset mode")
            reachable = sorted(totals[k] for k in range(v - offset, v + offset + 1))
            require(scores["single_offset_all_cells_lower_bound"][v] == reachable[0], "global shared-offset certificate")


def main():
    plan = load(HERE / "protocol.json")
    _, (matched, _, _), parent_plan, _, _ = bind(plan)
    result = load(HERE / "results/study.json")
    require(result["freeze_sha256"] == digest(HERE / "freeze.json"), "exact captured version")
    start, stop = plan["nominal_cutoff_mV"]
    delta = plan["offset_mV"]
    levels = range(start - delta, stop + delta + 1)
    curves, count = independent_read(matched.SOURCE / "step5.csv.gz", levels)
    source = result["source_counts"]
    require(len(curves) == source["traces"] and count == source["samples"], "all archived measurement rows")
    keys = sorted({name[:2] for name in curves})
    ordered = [tuple(parent_plan["roles"][r]) for r in ROLES]
    tape = sha256()
    cells, extended = {}, {}
    for key in keys:
        traces = [curves[(*key, *corner)] for corner in ordered]
        for role, trace in zip(ROLES, traces, strict=True):
            for mv in levels:
                tape.update(encode([*key, role, mv, *trace[mv]]))
        energy = [{mv: end[2] for mv, end in curve.items()} for curve in traces]
        nominal = {v: independent_sign(energy, v, 0) for v in levels[:-1]}
        extended[key] = nominal
        cells[key] = {"nominal": {v: nominal[v] for v in range(start, stop)},
                      "shared_within_cell": {v: shared_sign(nominal, v, delta) for v in range(start, stop)},
                      "independent": {v: independent_sign(energy, v, delta) for v in range(start, stop)}}
        outcomes = result["cases"][f"{key[0]}/{key[1]}"]
        require(cells[key] == {m: expand(s, start, stop) for m, s in outcomes.items()}, "exact sign for every closed interval")
    require(tape.hexdigest() == result["endpoint_tape_sha256"], "independent exact charge and work at every threshold")
    check_groups(result, start, stop, delta, cells, extended)
    p, q = plan["primary_mV"]
    floor = plan["minimum_robust_cells"]
    independent = expand(result["cohort_positive_count_spans_mV"]["all"]["independent"], start, stop)
    primary = result["primary"]
    minimum = min(independent[i] for i in range(p, q))
    require(primary["minimum_certified_cells"] == minimum and primary["criterion_met"] == (minimum >= floor), "exact primary criterion")
    def fixed(a, b):
        return [list(k) for k in keys if all(cells[k]["independent"][v] == "positive" for v in range(a, b))]

    require(primary["fixed_cells_on_primary_range"] == fixed(p, q), "fixed robust cell roster")
    core = primary["core_mV_including_3000"]
    if core is None:
        require(independent[2999] < floor and independent[3000] < floor, "no qualifying core")
    else:
        a, b = core
        require(start <= a <= 3000 <= b <= stop and min(independent[i] for i in range(a, b)) >= floor
                and independent.get(a - 1, -1) < floor and independent.get(b, -1) < floor
                and primary["fixed_cells_across_core"] == fixed(a, b), "widest qualifying interval and its fixed cells")
    print(json.dumps({"status": "PASS", "independent_endpoints": len(curves) * len(levels),
                      "cell_interval_certificates": len(cells) * (stop - start) * len(MODES),
                      "cohort_interval_counts": len(result["cohort_positive_count_spans_mV"]) * (stop - start) * 4}))


if __name__ == "__main__":
    main()
