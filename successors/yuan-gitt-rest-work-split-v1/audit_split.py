"""Audit literal rest landmarks and the split by direct pulse intersections."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise
from zipfile import ZipFile

from run_split import ARCHIVE, BRANCHES, CAMPAIGNS, admit, bind, encode, need, recorded
from audit_transfer import source_knots


def intervals(pulses, direction, seconds):
    last = Q(pulses[-1]["q_mAh"])
    key = "v30_mV" if seconds == 1800 else "v180_mV"
    references = []
    for pulse in pulses:
        right = Q(pulse["q_mAh"])
        left = right - Q(pulse["pulse_charge_mAh"])
        lo, hi = (last - right, last - left) if direction == "charge" else (left, right)
        references.append((lo, hi, Q(pulse[key])))
    return references


def integrate(span, q):
    return sum((min(q, end) - start) * voltage for start, end, voltage in span if start < q)


def summarize(knots, totals):
    weights = dict.fromkeys(("positive", "negative", "equal"), Q(0))
    for (a, x), (b, y) in pairwise(zip(knots, totals, strict=True)):
        if x == y == 0:
            weights["equal"] += b - a
        elif min(x, y) >= 0:
            weights["positive"] += b - a
        elif max(x, y) <= 0:
            weights["negative"] += b - a
        else:
            root = (a * y - b * x) / (y - x)
            positive = root - a if x > 0 else b - root
            weights["positive"] += positive
            weights["negative"] += b - a - positive
    normalized = [value / q for q, value in zip(knots[1:], totals[1:], strict=True)]
    return {"mean_gap_range_mV": [min(normalized), max(normalized)],
            "full_depth_mV": normalized[-1],
            "sign_fractions": {k: v / knots[-1] for k, v in weights.items()}}


def independent_curves(archive, observations, terminal, counts):
    by_delay = {}
    for campaign, end in (("short", 1800), ("long", 10800)):
        voltages = observations[campaign]
        stored = terminal["runs"][campaign]
        need(stored["member"] == voltages["member"], "same terminal and reference run")
        with archive.open(stored["member"]) as handle:
            count, curves = source_knots(handle, end, 1800, BRANCHES)
        need(count == stored["rows"] == voltages["rows"]
             and encode(curves) == encode(voltages["curves"]), "literal charge and zero-current rest readback")
        counts["raw_source_records_checked"] += count
        for direction, pulses in curves.items():
            for pulse, source in zip(pulses, stored["pulses"][direction], strict=True):
                need(pulse["capacity_row"] == source["end_row"]
                     and pulse["pulse_charge_mAh"] == 1000 * Q(source["capacity_Ah"]),
                     "same terminal pulse capacity")
                counts["pulse_reference_pairs_checked"] += 1
                counts["zero_current_landmarks_checked"] += 1 + (campaign == "long")
        for time in sorted({1800, end}):
            by_delay[campaign, time] = {d: intervals(curves[d], d, time) for d in BRANCHES}
    return {"short_30": by_delay["short", 1800], "long_30": by_delay["long", 1800],
            "long_180": by_delay["long", 10800]}


def check_window(name, cut, exact, refs, limit):
    q = limit * Q(name)
    need(Q(cut["matched_mAh"]) == q, "same finite-rest work window")
    means = {}
    for reference, branches in refs.items():
        campaign = "short" if reference == "short_30" else "long"
        total = exact["runs"][campaign]["equal_charge_windows"][name]
        need(Q(total["matched_mAh"]) == q, "source terminal work at the same depth")
        energy = [Q(total[f"{d}_mWh"]) for d in BRANCHES]
        baseline = [integrate(branches[d], q) / 1000 for d in BRANCHES]
        delta = [v - b for v, b in zip(energy, baseline, strict=True)]
        t = Q(total["mean_voltage_gap_mV"])
        b = (baseline[0] - baseline[1]) * 1000 / q
        s = (delta[0] - delta[1]) * 1000 / q
        need(t == (energy[0] - energy[1]) * 1000 / q == b + s, "terminal work closes exactly")
        expected = {"branch_terminal_mWh": energy, "branch_reference_mWh": baseline, "branch_residual_mWh": delta,
                    "terminal_gap_mV": t, "rest_reference_gap_mV": b, "residual_gap_mV": s}
        need(encode(cut["runs"][reference]) == encode(expected), "independent charge-overlap work split")
        means[reference] = {k: v for k, v in expected.items() if k.endswith("_mV")}
    contrasts = {}
    for key, ref in (("common_30min", "long_30"), ("native_end", "long_180")):
        contrasts[key] = {k: v - means[ref][k] for k, v in means["short_30"].items()}
    change = {k: v - contrasts["common_30min"][k] for k, v in contrasts["native_end"].items()}
    need(change["terminal_gap_mV"] == 0 and change["rest_reference_gap_mV"] + change["residual_gap_mV"] == 0
         and encode(cut["campaign_contrast"]) == encode(contrasts)
         and encode(cut["native_minus_common_contrast_mV"]) == encode(change), "independent campaign contrast closure")


def audit(plan, transfer, terminal, parent, result, pin):
    need(result["study"] == plan["study"] and result["freeze_sha256"] == pin
         and result["archive_sha256"] == parent["archive_sha256"]
         and set(result["pairs"]) == set(terminal["pairs"]), "same admitted archive and types")
    counts = Counter()
    with ZipFile(ARCHIVE) as archive:
        for label, row in result["pairs"].items():
            exact = terminal["pairs"][label]
            ref = independent_curves(archive, transfer["pairs"][label], exact, counts)
            limit = Q(exact["common_mAh"])
            need(Q(row["common_mAh"]) == limit and row["type"] == exact["type"]
                 and set(row["windows"]) == set(plan["depths"]), "same type, support and work windows")
            knots = {Q(0), limit}
            for arms in ref.values():
                for parts in arms.values():
                    knots.update(end for _, end, _ in parts if end < limit)
            knots = sorted(knots)
            values = {key: [integrate(branches["charge"], q) - integrate(branches["discharge"], q) for q in knots]
                      for key, branches in ref.items()}
            for key, a, b in (("long_180_minus_30", "long_180", "long_30"),
                              ("short_minus_long_common", "short_30", "long_30"),
                              ("short_minus_long_native", "short_30", "long_180")):
                values[key] = [p - q for p, q in zip(values[a], values[b], strict=True)]
            check = {key: summarize(knots, vals) for key, vals in values.items()}
            need(row["reference_knots"] == len(knots) and encode(row["continuous_reference_gaps"]) == encode(check),
                 "independent continuous finite-rest profiles")
            counts["reference_intervals_checked"] += len(knots) - 1
            for name, cut in row["windows"].items():
                check_window(name, cut, exact, ref, limit)
                counts["matched_depths_checked"] += 1
                counts["inherited_terminal_windows_checked"] += len(CAMPAIGNS)
    return {"status": "PASS", **counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    *inputs, freeze = bind()
    result = recorded(admit(freeze, args.freeze_sha256), args.study_sha256)
    report = audit(*inputs, result, args.freeze_sha256)
    print(encode(report | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
