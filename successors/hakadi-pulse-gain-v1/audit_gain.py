"""Verify exact interval and dual bounds from literal charge traces."""

from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate, pairwise

from audit_pulse import SCALE, TICK_CHARGE, extrema, linear, read_pulses
from run_pulse import encoded, prior, require


def audit_dual(proof, volts, predictions):
    pair = {}
    for i, (vi, xi) in enumerate(zip(volts, predictions, strict=True)):
        for j, (vj, xj) in enumerate(zip(volts, predictions, strict=True)):
            pair[i, j] = (vi[0] - vj[1], xj[0] - xi[1]) if i != j else (Q(0), Q(0))
    lower = Q(proof["lower_residual_V"])
    gain = Q(proof["relaxed_gain"])
    require(lower >= 0 and gain >= 0 and max(b + m * gain for b, m in pair.values()) == 2 * lower,
            "attaining point on the relaxed contrast envelope")
    dual = [(i, j, Q(weight)) for i, j, weight in proof["dual"]]
    require(1 <= len(dual) <= 2 and sum(w for _, _, w in dual) == 1
            and all((i, j) in pair and w > 0 for i, j, w in dual), "convex combination of observed pair constraints")
    intercept = sum(w * pair[i, j][0] for i, j, w in dual)
    slope = sum(w * pair[i, j][1] for i, j, w in dual)
    require(intercept == 2 * lower and slope >= 0, "gain-uniform exact lower certificate")
    return lower


def audit(plan, context, previous, saved, marker):
    pulse_plan, archives, source, roles = context
    require(all(saved[k] == v for k, v in marker.items()) and saved["cells"].keys() == set(map(str, archives)),
            "complete frozen specimen roster")
    raw = prior.points(source, roles)
    anchors = list(map(Q, plan["charge_anchors_Ah"]))
    radius = Q(plan["shared_shift_radius_Ah"])
    tol, limit = Q(plan["fit_width_target_V"]), Q(plan["comparison_residual_V"])
    counts = Counter()
    roles_checked = []
    for cell, payload in archives.items():
        samples, pulses = read_pulses(payload, pulse_plan)
        upstream = previous["cells"][str(cell)]
        require(samples == upstream["source_rows"] and encoded(pulses) == encoded(upstream["pulse_windows"]),
                "source pulse integration, window means and clock")
        counts["pulse_source_rows"] += samples
        counts["pulses"] += len(pulses)
        traces = {}
        for role in roles:
            if role["cell"] != cell:
                continue
            rows = raw[role["name"]]
            q = [Q(tick, TICK_CHARGE) for tick in accumulate(
                ((t1 - t0)*(i1 + i0) for (t0, _, i0), (t1, _, i1) in pairwise(rows)), initial=0)]
            traces[role["label_rate_C"]] = q, [Q(v, SCALE) for _, v, _ in rows], [Q(i, SCALE) for _, _, i in rows]
            counts["static_source_rows"] += len(q)

        a, b = traces[1], traces[2]
        diffs = []
        for q in anchors:
            lo, hi = q - radius, q + radius
            require(all(trace[0][0] <= lo < hi <= trace[0][-1] for trace in (a, b)), "no static extrapolation")
            knots = sorted({lo, hi}.union(*(x[bisect_right(x, lo):bisect_left(x, hi)] for x, _, _ in (a, b))))
            dv = [linear(a[0], a[1], k) - linear(b[0], b[1], k) for k in knots]
            di = [linear(b[0], b[2], k) - linear(a[0], a[2], k) for k in knots]
            diffs.append((knots, dv, di))
            counts["difference_grid_knots"] += len(knots)

        windows = saved["cells"][str(cell)]
        require(windows.keys() == set(plan["response_windows"]), "both response windows recorded")
        for window in plan["response_windows"]:
            fit = windows[window]
            rule = plan["pulse_charge_model"]
            ratios = [linear([p["charge_Ah"][rule] for p in pulses],
                             [p["response"][window]["resistance_ohm"] for p in pulses], q) for q in anchors]
            old = upstream["transfer"][f"{rule}:{window}"]
            require(list(map(Q, fit["anchor_response_ohm"])) == ratios and
                    fit["gain_one_residual_V"] == old["fits"]["shared"]["minimum_residual_V"], "independent matched unit-gain comparison")
            cursor = -radius
            lowers = []
            for proof in fit["shift_cover"]:
                lo, hi = map(Q, proof["shift_Ah"])
                require(lo == cursor < hi <= radius, "contiguous ordered shift partition")
                cursor = hi
                voltages, predictions = [], []
                for q, (knots, dv, di), r in zip(anchors, diffs, ratios, strict=True):
                    voltages.append(extrema((knots, dv), q + lo, q + hi))
                    xlo, xhi = extrema((knots, di), q + lo, q + hi)
                    predictions.append((r * xlo, r * xhi))
                lowers.append(audit_dual(proof, voltages, predictions))
            require(cursor == radius and 1 <= len(lowers) <= plan["maximum_shift_splits"] + 1, "full bounded shift cover")
            counts["verified_shift_intervals"] += len(lowers)
            witness = fit["witness"]
            shift, gain = Q(witness["shift_Ah"]), Q(witness["gain"])
            require(-radius <= shift <= radius and gain >= 0, "admissible point witness")
            # Evaluate the measured source traces directly, independently of the difference grids.
            raw_errors = []
            for q, r in zip(anchors, ratios, strict=True):
                q += shift
                delta_v = linear(a[0], a[1], q) - linear(b[0], b[1], q)
                delta_i = linear(b[0], b[2], q) - linear(a[0], a[2], q)
                raw_errors.append(delta_v - gain * r * delta_i)
            low, high = min(raw_errors), max(raw_errors)
            bias, upper = (high + low) / 2, (high - low) / 2
            lower = min(lowers)
            require(Q(witness["bias_V"]) == bias and Q(witness["maximum_residual_V"]) == upper
                    and list(map(Q, witness["residuals_V"])) == [x - bias for x in raw_errors],
                    "literal measured point and uniform fitted bias")
            require(list(map(Q, fit["minimum_residual_V"])) == [lower, upper] and
                    0 <= lower <= upper and lower <= Q(fit["gain_one_residual_V"][1]) and
                    fit["width_target_met"] == (upper - lower <= tol) and
                    (fit["width_target_met"] or len(lowers) == plan["maximum_shift_splits"] + 1),
                    "same complete optimum enclosure and budget rule")
            classification = "within" if upper <= limit else ("above" if lower > limit else "unresolved")
            roles_checked.append({"cell": cell, "window": window, "target_classification": classification,
                                  "width_target_met": fit["width_target_met"]})
    return {"status": "PASS", "cases": roles_checked, "counts": dict(counts)}
