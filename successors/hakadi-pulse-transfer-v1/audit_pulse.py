"""Independent literal readback and certificate verification for HPPC transfer."""

from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
from itertools import accumulate, pairwise, product
import sys

from run_pulse import admit, arguments, bind, encoded, prior, recorded, require

TICK_CHARGE = 72000000000
SCALE = 10000


def read_pulses(payload, plan):
    rows = []
    for literal in payload.decode("ascii").splitlines()[1:]:
        step, flag, t, v, i = literal.split(",")
        rows.append((int(step), int(flag), int(t), int(Decimal(v)*SCALE), int(Decimal(i)*SCALE)))
    time_index = [r[2] for r in rows]
    selected = {step: [] for step in plan["discharge_pulse_steps"]}
    for k, r in enumerate(rows):
        if r[0] in selected and r[1] == plan["pulse_mode"]:
            selected[r[0]].append(k)
    first = selected[plan["discharge_pulse_steps"][0]][0]
    end = selected[plan["discharge_pulse_steps"][-1]][0]
    interval = rows[first:end+1]
    charges = {}
    for kind in plan["pulse_charge_models"]:
        net = [-r[4] if kind == "recorded" or r[1] != plan["rest_mode"] else 0 for r in interval]
        increments = (dt*(2*a + b-a) for (a, b), dt in
                      zip(pairwise(net), (b[2]-a[2] for a, b in pairwise(interval)), strict=True))
        charges[kind] = list(accumulate(increments, initial=0))

    def mean(picks, column):
        return Q(sum(rows[k][column] for k in picks), SCALE*len(picks))

    result = []
    for step, picks in selected.items():
        a, b = picks[0], picks[-1]
        t0, t1 = time_index[a], time_index[b]
        require(picks == list(range(a, b+1)), "literal pulse block has no foreign row")
        base = range(bisect_left(time_index, t0 - plan["pre_pulse_rest_ms"]), a)
        e0, e1 = plan["early_sample_window_ms"]
        early = range(bisect_left(time_index, t0 + e0), bisect_right(time_index, t0 + e1))
        ending = range(bisect_right(time_index, t1 - plan["end_sample_window_ms"]), b+1)
        v0, i0 = mean(base, 3), mean(base, 4)
        readings = {}
        for window, indices in (("early", early), ("end", ending)):
            v, i = mean(indices, 3), mean(indices, 4)
            readings[window] = {"sample_count": len(indices), "mean_current_A": i,
                                "mean_voltage_V": v, "resistance_ohm": (v - v0)/(i - i0)}
        result.append({"step": step, "first_ms": t0, "last_ms": t1, "pulse_rows": len(picks),
                       "charge_Ah": {key: Q(q[a-first], TICK_CHARGE) for key, q in charges.items()},
                       "rest_rows": len(base), "rest_voltage_V": v0, "rest_current_A": i0, "response": readings})
    return len(rows), result


def linear(xs, ys, x):
    i = bisect_left(xs, x)
    require(0 <= i < len(xs) and (i or xs[0] == x), "literal interpolation in observed support")
    if xs[i] == x:
        return ys[i]
    a, b = xs[i-1], xs[i]
    return ((b-x)*ys[i-1] + (x-a)*ys[i]) / (b-a)


def extrema(profile, a, b):
    xs, ys = profile
    points = ys[bisect_right(xs, a):bisect_left(xs, b)]
    points += [linear(xs, ys, a), linear(xs, ys, b)]
    return min(points), max(points)


def split_bounds(path, radius, dims):
    intervals = []
    for dim in range(dims):
        fork = path[dim::dims]
        k = int(fork, 2) if fork else 0
        step = 2*radius / (1 << len(fork))
        intervals.append((k*step - radius, (k+1)*step - radius))
    return intervals if dims == 2 else intervals * 2


def witness(grids, anchors, witness, mode, radius):
    shifts = tuple(map(Q, witness["shifts_Ah"]))
    require(len(shifts) == (1 if mode == "shared" else 2) and all(abs(v) <= radius for v in shifts),
            "candidate shifts stay inside registered domain")
    a, b = shifts if len(shifts) == 2 else shifts * 2
    values = [linear(*slow, q + a) - linear(*fast, q + b)
              for q, (slow, fast) in zip(anchors, grids, strict=True)]
    top, bottom = max(values), min(values)
    exact = {"shifts_Ah": shifts, "bias_V": (top+bottom)/2,
             "maximum_residual_V": (top-bottom)/2, "no_bias_residual_V": max(map(abs, values)),
             "signed_anchor_residuals_V": values}
    require(encoded(exact) == encoded(witness), "exact literal residual and minimax bias")
    return exact["maximum_residual_V"]


def audit(context, marker, result):
    plan, archives, source, roles = context
    rows = prior.points(source, roles)
    anchors = [Q(v) for v in plan["charge_anchors_Ah"]]
    radius = Q(plan["alignment_radius_Ah"])
    tolerance = Q(plan["uniform_residual_width_target_V"])
    require(result["status"] == "PASS" and all(result[k] == v for k, v in marker.items()) and
            list(map(Q, result["charge_anchors_Ah"])) == anchors and Q(result["alignment_radius_Ah"]) == radius and
            result["cells"].keys() == set(map(str, archives)), "same capture identity and registered roster")
    count = Counter()
    for cell, archive in archives.items():
        samples, responses = read_pulses(archive, plan)
        saved = result["cells"][str(cell)]
        require(samples == saved["source_rows"] and encoded(responses) == encoded(saved["pulse_windows"]),
                "literal pulse starts, charge, and response ratio")
        count["pulse_source_rows"] += samples
        count["pulses"] += len(responses)
        profile = {}
        for role in roles:
            if role["cell"] == cell:
                source_rows = rows[role["name"]]
                q = [Q(s, TICK_CHARGE) for s in accumulate(
                    ((t1 - t0)*(i0 + i1) for (t0, _, i0), (t1, _, i1) in pairwise(source_rows)), initial=0)]
                profile[role["label_rate_C"]] = (q, [(v, i) for _, v, i in source_rows])
                count["static_source_rows"] += len(q)
        modes = set(plan["alignment_models"])
        families = list(product(plan["pulse_charge_models"], plan["pulse_response_windows"]))
        require(saved["transfer"].keys() == {f"{a}:{b}" for a, b in families}, "all response comparisons")
        for rule, window in families:
            arm = saved["transfer"][f"{rule}:{window}"]
            ratios = [linear([r["charge_Ah"][rule] for r in responses],
                             [r["response"][window]["resistance_ohm"] for r in responses], q) for q in anchors]
            require(list(map(Q, arm["anchor_response_ohm"])) == ratios and arm["fits"].keys() == modes,
                    "literal anchors and alignment families")
            grids = []
            for anchor, ratio in zip(anchors, ratios, strict=True):
                local = []
                for rate in (1, 2):
                    xs, values = profile[rate]
                    i = max(0, bisect_left(xs, anchor-radius) - 1)
                    j = min(len(xs), bisect_right(xs, anchor+radius) + 1)
                    local.append((xs[i:j], [(v + i*ratio)/SCALE for v, i in values[i:j]]))
                grids.append(local)
            for mode, fit in arm["fits"].items():
                paths = sorted(fit["box_cov"])
                dims = 1 if mode == "shared" else 2
                require(all(set(k) <= {"0", "1"} for k in paths) and
                        sum(Q(1, 1 << len(k)) for k in paths) == 1 and
                        all(not b.startswith(a) for a, b in pairwise(paths)) and
                        len(paths) <= plan["maximum_box_splits"] + 1, "complete disjoint translation covering")
                lowers = []
                for address in paths:
                    bounds = split_bounds(address, radius, dims)
                    ranges = []
                    for q, pair in zip(anchors, grids, strict=True):
                        (a,b), (c,d) = [extrema(g, q+x, q+y) for g,(x,y) in zip(pair,bounds,strict=True)]
                        ranges.append((a-d, b-c))
                    lower = max(Q(0), (max(a for a,_ in ranges) - min(b for _,b in ranges))/2)
                    require(lower == Q(fit["box_cov"][address]), "exact complete interval lower proof")
                    lowers.append(lower)
                lower = min(lowers)
                upper = witness(grids, anchors, fit["witness"], mode, radius)
                require(not any(map(Q, fit["nominal"]["shifts_Ah"])) and
                        upper <= witness(grids, anchors, fit["nominal"], mode, radius) and
                        0 <= lower <= upper and [lower, upper] == list(map(Q, fit["minimum_residual_V"])) and
                        fit["target_width_met"] == (upper - lower <= tolerance) and
                        (fit["target_width_met"] or len(paths) == plan["maximum_box_splits"]+1),
                        "same enclosure and registered stopping rule")
                count["alignment_covers"] += 1
                count["continuous_boxes"] += len(paths)
    return {"status": "PASS", **count}


if __name__ == "__main__":
    args = arguments(False)
    context, method = bind()
    marker = admit(method, args.freeze_sha256)
    result = recorded(marker, args.study_sha256)
    out = audit(context, marker, result)
    sys.stdout.buffer.write(encoded(out | {"freeze_sha256": args.freeze_sha256, "study_sha256": args.study_sha256}))
