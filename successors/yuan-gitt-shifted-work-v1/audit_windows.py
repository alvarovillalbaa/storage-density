"""Certify each longest window against a separate reconstruction of logged work."""

import argparse
from bisect import bisect_left
from fractions import Fraction as Q
from heapq import merge
from itertools import groupby

from run_windows import UNIT, admit, bind, encode, iter_profiles, need, recorded
from audit_depth import independent_points, rebuild_run


def cut(points, index, x):
    hi, b = points[index]
    if x == hi:
        return b
    lo, a = points[index - 1]
    return Q(a * (hi - x) + b * (x - lo), hi - lo)


def upper_bound(points, width):
    """Prove that all intervals wider than width have strictly positive work."""
    if width == 0:
        return all(a < b for (_, a), (_, b) in zip(points, points[1:]))
    if width == points[-1][0]:
        return True
    latest_minimum = len(points) - 1
    suffix = [latest_minimum] * len(points)
    for i in range(len(points) - 2, -1, -1):
        if points[i][1] < points[latest_minimum][1]:
            latest_minimum = i
        suffix[i] = latest_minimum

    last_start = points[-1][0] - width
    originals = (x for x, _ in points if x <= last_start)
    shifted = (x - width for x, _ in points if x >= width)
    left = right = 0
    for start, _ in groupby(merge(originals, shifted)):
        end = start + width
        while points[left][0] < start:
            left += 1
        while points[right][0] < end:
            right += 1
        value = cut(points, left, start)
        if cut(points, right, end) < value:
            return False
        later = right + (points[right][0] == end)
        if later < len(points) and points[suffix[later]][1] <= value:
            return False
    return True


def certify(points, receipt, threshold):
    width = Q(receipt["longest_window_mAh"]) * UNIT / 1000
    need(receipt["limit_mV"] == threshold and 0 <= width <= points[-1][0], "valid window scope")
    if width == 0:
        need(receipt["witness_mAh"] is None and receipt["witness_mean_gap_mV"] is None, "no zero-width witness")
    else:
        a, b = (Q(q) * UNIT / 1000 for q in receipt["witness_mAh"])
        need(0 <= a < b <= points[-1][0] and b - a == width, "in-support nonempty witness")
        work = cut(points, bisect_left(points, (b,)), b) - cut(points, bisect_left(points, (a,)), a)
        observed = 1000 * work / width
        need(observed == Q(receipt["witness_mean_gap_mV"]) and observed <= threshold, "nonpositive adjusted witness")
    adjusted = [(x, y - Q(threshold * x, 1000)) for x, y in points] if threshold else points
    need(upper_bound(adjusted, width), "strict positivity beyond reported width")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, earlier, _, freeze = bind()
    saved = recorded(admit(freeze, args.freeze_sha256), args.study_sha256)
    knots = source_rows = pulse_samples = profiles = 0
    for label, campaign, points, rows, samples in iter_profiles(
            earlier, intake=rebuild_run, point_scan=independent_points):
        run = saved["pairs"][label]["runs"][campaign]
        need(len(points) == run["knots"], "same knot count in independently spaced branches")
        certify(points, run["nominal"], 0)
        certify(points, run["fixed_bias"], 2 * plan["branch_bias_mV"])
        profiles += 1
        knots += len(points)
        source_rows += rows
        pulse_samples += samples
    need(profiles == 10 and source_rows == saved["source_rows"] and pulse_samples == saved["pulse_samples"],
         "complete source recount")
    print(encode({"status": "PASS", "study_sha256": args.study_sha256, "certified_windows": 2 * profiles,
                  "run_knots_checked": knots, "source_rows": source_rows, "pulse_samples": pulse_samples,
                  "parent_windows_reconciled": 4 * profiles}).decode(), end="")


if __name__ == "__main__":
    main()
