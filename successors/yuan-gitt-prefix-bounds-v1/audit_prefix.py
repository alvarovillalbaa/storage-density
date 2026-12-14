"""Verify bounds directly from stored chords and feasible polygonal curves."""

from collections import defaultdict
from fractions import Fraction as Q


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify_curve(vertices, final, horizon, prefix, error):
    points = [(a, Q(y)) for a, y in vertices]
    need(points[0][0] == 0 and points[-1] == (horizon, final), "witness covers the forecast horizon")
    previous_slope = None
    for (a, ya), (b, yb) in zip(points, points[1:]):
        need(a < b and ya <= yb, "increasing witness time and nondecreasing voltage")
        slope = (yb - ya) / (b - a)
        need(previous_slope is None or previous_slope >= slope, "concave witness")
        previous_slope = slope
        # Test each observed value using fixed integer units within this segment.
        height_den = ya.denominator * yb.denominator
        yl, yr = ya.numerator * yb.denominator, yb.numerator * ya.denominator
        denom = height_den * (b - a)
        for t in range(a, min(b, len(prefix) - 1) + 1):
            position = yl * (b - t) + yr * (t - a)
            need((prefix[t] - error) * denom <= position <= (prefix[t] + error) * denom,
                 "witness matches source voltage allowance")


def verify_bound(row, prefix, eb, horizon, final):
    if row["status"] == "prefix_excluded":
        a, t, b = row["prefix_obstruction"]
        need(0 <= a <= t <= b < len(prefix) and a < b, "exclusion is addressed to prefix samples")
        lo_a = max(prefix[:a + 1]) - eb
        lo_b = max(prefix[:b + 1]) - eb
        need(lo_a * (b - t) + lo_b * (t - a) > (prefix[t] + eb) * (b - a),
             "actual chord violates an upper reading bound")
        return 0

    lo, hi = map(Q, row["oriented_endpoint_range_uV"])
    need(lo == max(prefix) - eb and lo <= hi, "sharp lower endpoint from monotonicity")
    a, b = row["limiting_pair_s"]
    need(0 <= a < b < len(prefix), "upper witness addresses two ordered prefix samples")
    preceding_min = max(prefix[:a + 1]) - eb
    middle_max = prefix[b] + eb
    need((b - a) * (hi - middle_max) == (horizon - b) * (middle_max - preceding_min),
         "limiting continuation chord proves upper endpoint")
    verify_curve(row["min_witness"], lo, horizon, prefix, eb)
    verify_curve(row["max_witness"], hi, horizon, prefix, eb)
    actual_status = "measured_below" if final < lo - eb else "measured_above" if final > hi + eb else "covered"
    need(row["status"] == actual_status and Q(row["widened_halfwidth_uV"]) == (hi - lo + 2 * eb) / 2,
         "held-out status and forecast precision")
    return 2 * len(prefix)


def audit(plan, readings, marker, result):
    need(all(result[k] == v for k, v in marker.items()), "original study marker")
    scenarios = [(t, e) for t in plan["prefix_end_s"] for e in plan["reading_halfwidth_mV"]]
    checked = 0
    totals = defaultdict(lambda: defaultdict(int))
    for (address, prefix, final), rest in zip(readings, result["rests"], strict=True):
        need(all(rest[k] == v for k, v in address.items()) and rest["oriented_final_reading_uV"] == final,
             "same original complete rest roster")
        for (t, e), row in zip(scenarios, rest["forecasts"], strict=True):
            need(row["prefix_s"] == t and row["reading_halfwidth_mV"] == e, "all registered prefix roles")
            checked += verify_bound(row, prefix[:t + 1], e * 1000, plan["reference_s"], final)
            for scope in (address["direction"], "all"):
                levels = totals[f"{t}:{e}", scope]
                levels["total"] += 1
                levels[row["status"]] += 1
                if row["status"] != "prefix_excluded":
                    within = Q(row["widened_halfwidth_uV"]) <= plan["maximum_midpoint_error_mV"] * 1000
                    levels["within_midpoint_budget"] += within
                    levels["covered_within_midpoint_budget"] += within and row["status"] == "covered"
    reported = {(key, polarity): counts for key, group in result["summary"].items() for polarity, counts in group.items()}
    need(reported == totals and len(result["rests"]) == 200, "complete checked result totals")
    return {
        "status": "PASS",
        "forecast_roles": len(result["rests"]) * len(scenarios),
        "prefix_witness_points": checked,
        "excluded_prefix_roles": sum(row["status"] == "prefix_excluded" for r in result["rests"] for row in r["forecasts"]),
    }
