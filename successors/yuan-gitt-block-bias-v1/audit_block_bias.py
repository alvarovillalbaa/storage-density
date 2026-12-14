"""Check affine chord certificates and feasible curves against source voltages."""

from collections import Counter
from fractions import Fraction as Q

from audit_prefix import need, verify_bound
from run_sparse_reading import admitted_rests


def block_proof(card, readings, error, horizon, start, size, final):
    left = right = None
    impossible = False
    checks = Counter()
    for a, t, b, i, j in card["cuts"]:
        need(not impossible and 0 <= i <= a <= t <= b < len(readings) and a < b and 0 <= j <= b,
             "chord and monotonic source bounds")
        # Normalize the chord weights before combining the original voltages.
        left_weight = Q(b-t, b-a)
        right_weight = 1-left_weight
        weighted = left_weight*readings[i] + right_weight*readings[j]
        difference = weighted - readings[t] - 2*error
        block = range(start, start + size)
        coefficient = (t in block) - left_weight*(i in block) - right_weight*(j in block)
        if coefficient == 0:
            need(difference > 0, "an offset-independent incompatibility")
            impossible = True
        else:
            endpoint = -difference / coefficient
            if coefficient > 0:
                right = min(right, endpoint) if right is not None else endpoint
            else:
                left = max(left, endpoint) if left is not None else endpoint
            impossible = left is not None and right is not None and left > right
        checks["affine_chords_checked"] += 1
    need(bool(card["cuts"]) and impossible == (card["bias_uV"] is None), "finite certificate classifies the block")
    if impossible:
        need("scaled_forecast" not in card, "no forecast for an excluded block")
        checks["impossible_blocks"] += 1
        return checks

    correction = Q(card["bias_uV"])
    if correction < 0:
        need(right == correction and (left is None or left <= correction), "strict upper bound excludes every closer bias")
    else:
        need(0 < correction == left and (right is None or correction <= right), "strict lower bound excludes every closer bias")
    p, q = correction.numerator, correction.denominator
    corrected = [q*y - p*(start <= t < start+size) for t, y in enumerate(readings)]
    forecast = card["scaled_forecast"]
    need(forecast["status"] != "prefix_excluded", "check both attaining forecast curves")
    checks["witness_readings_checked"] += verify_bound(forecast, corrected, q*error, horizon, q*final)
    checks["feasible_blocks"] += 1
    return checks


def audit(plan, parent, source, baseline, study, marker):
    need(all(study[k] == v for k, v in marker.items()), "same study marker")
    screen, stop, horizon = (plan[k] for k in ("exclude_at_s", "fit_prefix_end_s", "forecast_s"))
    error = plan["reading_halfwidth_uV"]
    observed = iter(study["rests"])
    counts = Counter()
    summary = []
    for (address, readings, final), old in zip(admitted_rests(parent, source), baseline["rests"], strict=True):
        need(all(old[k] == v for k, v in address.items()) and final == old["oriented_final_reading_uV"],
             "same complete archival roster and held-out addresses")
        counts["archive_rests_checked"] += 1
        role, = (r for r in old["forecasts"] if r["prefix_s"] == screen and 1000*r["reading_halfwidth_mV"] == error)
        verify_bound(role, readings[:screen+1], error, horizon, final)
        if role["status"] != "prefix_excluded":
            continue
        rest = next(observed)
        need(all(rest[k] == v for k, v in address.items()), "preserve each original exclusion")
        by_size = {}
        for size in plan["block_sizes_samples"]:
            schedule = rest["by_block_size"][str(size)]
            fitted = []
            for start, row in zip(range(screen+1), schedule["blocks"], strict=True):
                need(row["start_s"] == start, "every block touching the first minute")
                counts.update(block_proof(row, readings[:stop+1], error, horizon, start, size, final))
                if row["bias_uV"] is not None:
                    fitted.append(row)
            smallest = min((abs(Q(row["bias_uV"])) for row in fitted), default=None)
            winners = [row for row in fitted if abs(Q(row["bias_uV"])) == smallest]
            need([row["start_s"] for row in winners] == schedule["best_starts_s"], "complete attaining minimum set")
            by_size[str(size)] = {"minimum_absolute_bias_uV": None if smallest is None else str(smallest),
                                  "feasible_blocks": len(fitted),
                                  "minima": [{"start_s": row["start_s"], "bias_uV": row["bias_uV"],
                                              "forecast_status": row["scaled_forecast"]["status"],
                                              "halfwidth_uV": str(Q(row["scaled_forecast"]["widened_halfwidth_uV"])
                                                                 / Q(row["bias_uV"]).denominator)}
                                             for row in winners]}
        summary.append({"cell": address["cell"], "rest_step": address["rest_step"], "by_block_size": by_size})
    need(next(observed, None) is None and len(summary) == 6 and counts["archive_rests_checked"] == 200,
         "same cohort and all six exclusions verified")
    feasible = {str(size): sum(r["by_block_size"][str(size)]["feasible_blocks"] > 0 for r in summary)
                for size in plan["block_sizes_samples"]}
    return {"status": "PASS", **counts, "excluded_rests_checked": len(summary),
            "rests_compatible_by_block_size": feasible, "rest_minima": summary}
