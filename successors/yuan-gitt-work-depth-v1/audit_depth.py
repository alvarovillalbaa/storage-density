"""Rebuild the charge-axis profiles from literal row records and audit replay."""

import argparse
from bisect import bisect_left
import csv
from fractions import Fraction as Q
from io import TextIOWrapper
from itertools import groupby

from depth import UNIT
from run_depth import BRANCHES, DIRECTIONS, HEADER, admit, bind, check_pulse, encode, evaluate, need, pulse_indices, recorded


def exact_tick(value):
    point = Q(value) * UNIT
    need(point.denominator == 1, "exact audit scale")
    return point.numerator


def rebuild_run(archive, run):
    expected = pulse_indices(run)
    spans = {d: [] for d in BRANCHES}
    row_count = sample_count = 0
    with TextIOWrapper(archive.open(run["member"]), encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        need(tuple(reader.fieldnames) == HEADER, "literal audit headers")
        for state, group in groupby(reader, lambda r: (r[HEADER[1]], r[HEADER[4]])):
            current = []
            for row in group:
                row_count += 1
                need(len(row) == len(HEADER) and int(row[HEADER[0]]) == row_count, "literal row sequence")
                if state[0] in DIRECTIONS:
                    point = exact_tick(row[HEADER[7]]), exact_tick(row[HEADER[8]])
                    if not current or point != current[-1]:
                        current.append(point)
                    sample_count += 1
            if not current:
                continue
            direction = DIRECTIONS[state[0]]
            spans[direction].append(current)
            check_pulse(expected[row_count], direction, current[-1], len(spans[direction]))
            need(current[0] == (0, 0) and all(q0 < q1 and w0 <= w1
                 for (q0, w0), (q1, w1) in zip(current, current[1:])), "literal monotone pulse ledger")
    need(row_count == run["rows"] and [len(spans[d]) for d in BRANCHES] == [20, 20], "audit archive roster")
    curves = []
    for direction, pulses in spans.items():
        curve = [(0, 0)]
        backward = direction == "charge"
        for pulse in reversed(pulses) if backward else pulses:
            base_q, base_w = curve[-1]
            if backward:
                end_q, end_w = pulse[-1]
                curve.extend((base_q + end_q - q, base_w + end_w - w) for q, w in reversed(pulse[:-1]))
            else:
                curve.extend((base_q + q, base_w + w) for q, w in pulse[1:])
        curves.append(curve)
    return curves, row_count, sample_count


def direct_cut(points, depth):
    index = bisect_left(points, (depth,))
    hi, b = points[index]
    if hi == depth:
        return Q(b)
    lo, a = points[index - 1]
    return Q(a * (hi - depth) + b * (depth - lo), hi - lo)


def independent_points(branches, anchors):
    end = max(anchors)
    present = set(anchors)
    for branch in branches:
        present.update(q for q, _ in branch[:bisect_left(branch, (end,))])
    for q in sorted(present):
        yield q, tuple(direct_cut(branch, q) for branch in branches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, earlier, freeze = bind()
    saved = recorded(admit(freeze, args.freeze_sha256), args.study_sha256)
    expected = evaluate(plan, earlier, args.freeze_sha256, rebuild_run, independent_points)
    need(encode(expected) == encode(saved), "independent depth curves and exact summaries match")
    print(encode({"status": "PASS", "study_sha256": args.study_sha256,
                  "merged_knots_independently_checked": sum(p["knots"] for p in saved["pairs"].values()),
                  "parent_windows_reconciled": 8 * len(saved["pairs"]), "pulses_checked": 400,
                  "source_records_checked": saved["archival_records_checked"],
                  "pulse_samples_checked": saved["pulse_samples_checked"]}).decode(), end="")


if __name__ == "__main__":
    main()
