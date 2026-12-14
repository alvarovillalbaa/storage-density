"""Verify raw charge knots, pointwise differences and the global offset optimum."""

import argparse
from fractions import Fraction as Q
from itertools import groupby, pairwise
from zipfile import ZipFile

from run_transfer import ARCHIVE, admit, bind, encode, need, recorded
from audit_rest import clock_ms


def source_knots(binary, end, delay, directions):
    next(binary)
    n = 0

    def source_rows():
        nonlocal n
        for line in binary:
            row = line.rstrip(b"\r\n").split(b",")
            n += 1
            need(len(row) == 11 and int(row[0]) == n, "independent record numbers")
            yield row

    curves = {k: [] for k in directions}
    total = dict.fromkeys(curves, Q(0))
    pulse = None
    for step, group in groupby(source_rows(), key=lambda r: int(r[4])):
        if step <= 2:
            for _ in group:
                pass
        elif step % 2:
            first = last = next(group)
            need(first[1] in (b"CC Chg", b"CC DChg") and Q(first[7].decode("ascii")) == 0, "literal pulse origin")
            direction = "charge" if first[1] == b"CC Chg" else "discharge"
            for last in group:
                need(last[1] == first[1], "consistent CC direction")
            energy = Q(last[7].decode("ascii")) * 1000
            total[direction] += energy
            pulse = (direction, {"pulse_step": step, "capacity_row": int(last[0]), "pulse_charge_mAh": energy,
                                 "q_mAh": total[direction], "pulse_duration_ms": clock_ms(last[9]), "voltage_rows": {}})
        else:
            need(pulse is not None and pulse[1]["pulse_step"] + 1 == step, "paired consecutive pulse and rest")
            d, knot = pulse
            count = 0
            for second, row in enumerate(group):
                count += 1
                if second in (end, delay):
                    need(row[1] == b"Rest" and clock_ms(row[9]) == 1000 * second
                         and Q(row[5].decode("ascii")) == 0, "independent recorded rest delay")
                    field = "v30_mV" if second == delay else "v180_mV"
                    knot[field] = Q(row[6].decode("ascii")) * 1000
                    knot["voltage_rows"][str(second)] = int(row[0])
            need(count == end + 1, "full source rest length")
            curves[d].append(knot)
            pulse = None
    need(pulse is None, "no unpaired pulse")
    return n, curves


def prediction(long, q, field):
    for a, b in pairwise(long):
        lo, hi = a["q_mAh"], b["q_mAh"]
        if lo <= q <= hi:
            return ((hi - q) * a[field] + (q - lo) * b[field]) / (hi - lo)
    raise ValueError("audited point needs interpolation support")


def beat_interval(left, right, target):
    lower, upper = Q(0), Q(1)
    for a, b in zip(left, right, strict=True):
        if a == b:
            if abs(a) >= target:
                return False
            continue
        l, u = sorted(((-target - a) / (b - a), (target - a) / (b - a)))
        lower = max(lower, l)
        upper = min(upper, u)
    return lower < upper


def deltas(short, long, shift):
    at = short["q_mAh"] + shift
    a = prediction(long, at, "v30_mV")
    b = prediction(long, at, "v180_mV")
    return short["v30_mV"] - a, a - b, short["v30_mV"] - b


def verify_points(given, short, long, shift):
    need(len(given) == len(short), "complete interpolation cohort")
    values = []
    for record, knot in zip(given, short, strict=True):
        implied = deltas(knot, long, shift)
        stored = tuple(Q(record[k]) for k in ("campaign_mV", "long_rest_mV", "combined_mV"))
        need(record["pulse_step"] == knot["pulse_step"] and implied == stored, "literal interpolated voltage components")
        values.append(implied)
    return values


def verify_comparison(short, long, band, record):
    lo, hi = long[0]["q_mAh"], long[-1]["q_mAh"]
    on_hull = [s for s in short if lo <= s["q_mAh"] <= hi]
    equal = record["equal_throughput"]
    values = verify_points(equal["points"], on_hull, long, 0)
    need(equal["campaign_above_band"] == sum(abs(a) > band for a, _, _ in values)
         and equal["campaign_dominates_remaining"] == sum(abs(a) > abs(b) for a, b, _ in values),
         "literal matched-throughput counts")
    raised = record["common_translation"]
    radius = min(lo, short[0]["pulse_charge_mAh"])
    shift, goal = Q(raised["attaining_shift_mAh"]), Q(raised["best_max_abs_campaign_mV"])
    need(Q(raised["radius_mAh"]) == radius and -radius <= shift <= radius, "registered common shift")
    core = [s for s in on_hull if all(lo <= s["q_mAh"] + p <= hi for p in (-radius, radius))]
    realized = verify_points(raised["points"], core, long, shift)
    need(max(abs(a) for a, _, _ in realized) == goal and
         max(abs(deltas(s, long, 0)[0]) for s in core) == Q(raised["unshifted_max_abs_campaign_mV"]),
         "attained exact translation objective")
    events = {-radius, radius}
    for q in (s["q_mAh"] for s in core):
        events.update(l["q_mAh"] - q for l in long if q - radius < l["q_mAh"] < q + radius)
    defects = [[deltas(row, long, e)[0] for row in core] for e in sorted(events)]
    need(all(not beat_interval(a, b, goal) for a, b in pairwise(defects)), "complete strict-better exclusion")
    return len(values), len(core), len(events) - 1


def audit(plan, short_names, long_names, earlier, study, pin):
    need(study["study"] == plan["study"] and study["freeze_sha256"] == pin
         and study["archive_sha256"] == earlier["source_sha256"] and set(study["pairs"]) == set(short_names),
         "same frozen source pair roster")
    scanned = same = shifted = intervals = 0
    delay, reference, directions = plan["shared_delay_s"], plan["reference_s"], plan["directions"]
    with ZipFile(ARCHIVE) as z:
        for label in plan["cell_labels"]:
            result = study["pairs"][label]
            curves = {}
            for role, member, end in (("short", short_names[label], delay), ("long", long_names[label], reference)):
                with z.open(member) as f:
                    n, knots = source_knots(f, end, delay, directions)
                need(encode(result[role]) == encode({"rows": n, "member": member, "curves": knots}),
                     "exact reconstructed capacity and voltage knots")
                curves[role] = knots
                scanned += n
            for d in directions:
                n, m, k = verify_comparison(curves["short"][d], curves["long"][d],
                                            plan["comparison_band_mV"], result["comparisons"][d])
                same += n
                shifted += m
                intervals += k
    return {"status": "PASS", "source_rows": scanned, "raw_pulse_knots": 2 * len(short_names) * len(directions) * plan["pulses_per_direction"],
            "matched_throughput_knots": same, "uniformly_supported_shift_knots": shifted,
            "exact_minimizers_verified": len(short_names) * len(directions), "offset_intervals_checked": intervals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    *bound, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    study = recorded(marker, args.study_sha256)
    report = audit(*bound, study, args.freeze_sha256)
    print(encode(report | {"study_sha256": args.study_sha256}).decode(), end="")
