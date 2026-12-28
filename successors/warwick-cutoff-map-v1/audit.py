"""Rebuild energies and interval classifications independently from source CSVs."""

from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import pairwise, product
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from run import HERE, bind, digest, load, require


def simpson(left, right, portion=Q(1)):
    a, v0, i0 = left
    b, v1, i1 = right
    v, current = v0 + portion * (v1 - v0), i0 + portion * (i1 - i0)
    return (b - a) * portion * (v0 * i0 + (v0 + v) * (i0 + current) + v * current) / 21600


def spectrum(rows, points):
    keys, indexes, energy = [-rows[0][1]], [0], [Q(0)]
    for n, (left, right) in enumerate(pairwise(rows), 1):
        require(right[0] >= left[0] and min(*left[1:], *right[1:]) > 0, "source order and discharge power")
        energy.append(energy[-1] + simpson(left, right))
        if -right[1] > keys[-1]:
            keys.append(-right[1])
            indexes.append(n)
    curve = {}
    for mv in points:
        cutoff = Q(mv, 1000)
        stop = bisect_left(keys, -cutoff)
        if stop == 0:
            curve[mv] = Q(0)
        elif stop == len(keys):
            curve[mv] = None
        else:
            n = indexes[stop]
            left, right = rows[n - 1], rows[n]
            part = (left[1] - cutoff) / (left[1] - right[1])
            curve[mv] = energy[n - 1] + simpson(left, right, part)
    return curve


def read(archive, manifest, points):
    source = defaultdict(dict)
    row_count = 0
    with ZipFile(archive) as bundle:
        for entry in manifest["members"]:
            cells = defaultdict(list)
            with io.TextIOWrapper(bundle.open(entry["member"]), encoding="latin1", newline="") as f:
                for row in csv.reader(f):
                    if row[:2] == ["11", "DCH"]:
                        cells[int(row[4])].append((Q(row[2]), Q(row[7]), -Q(row[8])))
            for repeat, rows in cells.items():
                source[entry["cell"], entry["temperature_C"]][repeat] = spectrum(rows, points)
                row_count += len(rows)
    return source, row_count


def ratio_box(low_energy, high_energy):
    if None in low_energy or None in high_energy or low_energy[0] <= 0:
        return None
    ref_low, cold_low, warm_low, actual_low = low_energy
    ref_high, cold_high, warm_high, actual_high = high_energy
    return warm_low * cold_low / ref_high - actual_high, warm_high * cold_high / ref_low - actual_low


def zero_offset(curves, mv):
    bounds = ratio_box([c[mv + 1] for c in curves], [c[mv] for c in curves])
    if bounds is None:
        return "unsupported"
    if bounds[0] > 0:
        return "positive"
    if bounds[1] < 0:
        return "negative"
    return "unresolved"


def shifted(pattern, mv, radius):
    earliest, latest = mv - radius, mv + radius
    reachable = [pattern[v] for v in range(earliest, latest + 1)]
    if "unsupported" in reachable:
        return "unsupported"
    if all(s == "positive" for s in reachable):
        return "positive"
    if all(s == "negative" for s in reachable):
        return "negative"
    if "positive" in reachable[1:-1] and "negative" in reachable[1:-1]:
        return "both_signs"
    return "unresolved"


def extreme_error(roles, mv, radius, favorable):
    earliest_stop, latest_stop = mv + radius, mv - radius
    destinations = (earliest_stop, latest_stop, latest_stop, earliest_stop)
    operations = (min, max, max, min)
    if not favorable:
        destinations = (latest_stop, earliest_stop, earliest_stop, latest_stop)
        operations = (max, min, min, max)
    certificates = []
    for delta in (1, 0):
        energies = []
        for repeats, x, op in zip(roles, destinations, operations, strict=True):
            values = [curve[x + delta] for curve in repeats]
            energies.append(None if None in values else op(values))
        certificates.append(energies)
    return ratio_box(*certificates)


def separate(roles, mv, radius):
    worst = extreme_error(roles, mv, radius, False)
    best = extreme_error(roles, mv, radius, True)
    if worst is None or best is None:
        return "unsupported"
    if worst[0] > 0:
        return "positive"
    if best[1] < 0:
        return "negative"
    return "both_signs" if worst[1] < 0 < best[0] else "unresolved"


def expand(spans, start, stop):
    bins = {}
    edge = start
    before = None
    for left, right, state in spans:
        require(left == edge and left < right and state != before, "canonical complete span")
        bins.update({mv: state for mv in range(left, right)})
        edge, before = right, state
    require(edge == stop, "full cutoff range covered")
    return bins


def main(archive):
    plan = load(HERE / "protocol.json")
    _, _, manifest, _ = bind(plan, archive)
    expected = load(HERE / "results/study.json")
    require(expected["freeze_sha256"] == digest(HERE / "freeze.json"), "freeze linkage")
    start, stop, offset = (plan[k] for k in ("start_mV", "end_mV", "offset_mV"))
    points = range(start - offset, stop + offset + 1)
    source, rows = read(archive, manifest, points)
    energy = sha256()
    discharges = sum(map(len, source.values()))
    for (cell, temperature), cycles in sorted(source.items()):
        for cycle, curve in sorted(cycles.items()):
            for mv, value in curve.items():
                energy.update(f"{cell}|{temperature}|{cycle}|{mv}|{value}\n".encode())
    require(energy.hexdigest() == expected["endpoint_energy_tape_sha256"] and rows == expected["counts"]["source_rows"],
            "exact independent Simpson energies and original row count")
    require(discharges * len(points) == expected["counts"]["endpoint_energies"], "all discharge roles evaluated")
    total = 0
    criteria = []
    for cold in plan["cold_C"]:
        block = expected["cold_C"][str(cold)]
        joint = defaultdict(set)
        for donor, target in product(range(789, 793), range(793, 797)):
            roles = [source[k] for k in ((donor, 25), (donor, cold), (target, 25), (target, cold))]
            first = [r[1] for r in roles]
            repeated = [list(r.values()) for r in roles]
            pattern = {mv: zero_offset(first, mv) for mv in points[:-1]}
            pair = block["pairings"][f"{donor}/{target}"]
            reported = {m: expand(pair[m], start, stop) for m in plan["modes"]}
            for mv in range(start, stop):
                claims = (pattern[mv], shifted(pattern, mv, offset), separate([[c] for c in first], mv, offset),
                          separate(repeated, mv, offset))
                for mode, claim in zip(plan["modes"], claims, strict=True):
                    require(reported[mode][mv] == claim, f"audited {cold} C {donor}/{target} {mv} mV {mode}")
                    joint[mode, mv].add(claim)
                    total += 1
        for mode in plan["modes"]:
            predicted = {}
            for mv in range(start, stop):
                pool = joint[mode, mv]
                outcome = "opposite_pair_signs" if "positive" in pool and "negative" in pool else "varies_by_pair"
                predicted[mv] = next(iter(pool)) if len(pool) == 1 else outcome
            record = block["common"][mode]
            require(expand(record["spans_mV"], start, stop) == predicted and
                    Counter(predicted.values()) == record["widths_mV"], "all common widths and spans")
            if mode == "nominal":
                criteria.append({"positive", "negative"} <= set(predicted.values()))
    require(total == expected["counts"]["pair_bin_classifications"] and all(criteria) == expected["primary_criterion_met"],
            "complete matrix and nominal sign decision")
    print(json.dumps({"status": "PASS", "source_rows": rows, "energies": discharges * len(points),
                      "pair_bin_classifications": total}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
