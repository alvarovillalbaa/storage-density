"""Check literal sparse-clock curves and all necessary deletion branches."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product

from run_sampling import admitted_rests, forecast, need, tallies
from audit_sparse_reading import exclude_improvement


def curve(points, endpoint, horizon, prefix, removed, error, counts):
    vertices = [(t, Q(y)) for t, y in points]
    active = [(t, y) for t, y in prefix.items() if t not in removed]
    need(vertices[0][0] == active[0][0] and vertices[-1] == (horizon, endpoint), "curve covers retained clock and endpoint")
    position, previous = 0, None
    for (a, x), (b, y) in zip(vertices, vertices[1:]):
        need(a < b and x <= y, "increasing time and nondecreasing voltage")
        slope = (y-x)/(b-a)
        need(previous is None or previous >= slope, "nonincreasing secant slope")
        previous = slope
        left, right = x.numerator*y.denominator, y.numerator*x.denominator
        denominator = (b-a)*x.denominator*y.denominator
        while position < len(active) and active[position][0] <= b:
            t, measurement = active[position]
            value = left*(b-t)+right*(t-a)
            need(t >= a and (measurement-error)*denominator <= value <= (measurement+error)*denominator,
                 "curve matches literal selected sample")
            position += 1
    need(position == len(active), "check every retained sample")
    counts["witness_readings_checked"] += position


def check_mask(card, prefix, error, horizon, removed, counts):
    active = set(prefix)-set(removed)
    if "conflict" in card:
        a, t, b = card["conflict"]
        i, j = card["support_s"]
        need({a, t, b, i, j} <= active and a < b and i <= a <= t <= b and j <= b,
             "chord obstruction addresses retained physical times")
        need((prefix[i]-error)*(b-t)+(prefix[j]-error)*(t-a) > (prefix[t]+error)*(b-a), "literal conflict")
        counts["strict_conflicts_checked"] += 1
        return None, {i, j, t}
    lo, hi = map(Q, card["range_uV"])
    i = card["lower_s"]
    a, j, b = card["upper_s"]
    need({i, a, j, b} <= active and j <= a < b and lo <= hi, "bounds depend on retained readings")
    cap, floor = prefix[b]+error, prefix[j]-error
    need(lo == prefix[i]-error and (hi-cap)*(b-a) == (cap-floor)*(horizon-b), "exact literal global bounds")
    curve(card["lower_curve"], lo, horizon, prefix, removed, error, counts)
    curve(card["upper_curve"], hi, horizon, prefix, removed, error, counts)
    counts["bound_pairs_checked"] += 1
    return (lo, hi), ({i}, {j, b})


def check_case(row, prefix, error, horizon, budgets, final, counts):
    nodes = {}
    for card in row["states"]:
        mask = tuple(card["removed_s"])
        need(mask not in nodes and mask == tuple(sorted(set(mask))) and set(mask) <= prefix.keys()
             and len(mask) <= max(budgets), "each proof mask has distinct sampled readings")
        nodes[mask] = check_mask(card, prefix, error, horizon, mask, counts)
    need(set(row["by_budget"]) == set(map(str, budgets)), "every registered allowance")
    for k in budgets:
        arm = row["by_budget"][str(k)]
        if arm["status"] == "prefix_excluded":
            exclude_improvement(nodes, (), k, "feasible", None, counts)
        else:
            ends = tuple(map(Q, arm["oriented_endpoint_range_uV"]))
            for index, name in enumerate(("lower", "upper")):
                mask = tuple(arm[f"{name}_removed_s"])
                need(len(mask) <= k and nodes[mask][0][index] == ends[index], "published endpoint is attained")
                exclude_improvement(nodes, (), k, name, ends[index], counts)
            observation = final-error, final+error
            if arm["status"] == "covered":
                mask = tuple(arm["heldout_removed_s"])
                lo, hi = nodes[mask][0]
                need(len(mask) <= k and lo <= observation[1] and hi >= observation[0],
                     "one attainable interval intersects the literal held-out reading")
            else:
                need(arm["status"] == "heldout_incompatible" and arm["heldout_removed_s"] is None, "explicit miss")
                exclude_improvement(nodes, (), k, "coverage", observation, counts)
            need(Q(arm["widened_halfwidth_uV"]) == (ends[1]-ends[0])/2+error, "held-out midpoint error halfwidth")
        counts["forecast_roles_checked"] += 1


def brute_interval(samples, omit, horizon, error):
    kept = [(t, v) for t, v in samples.items() if t not in omit]
    lower = [(t, max(v for _, v in kept[:i+1])-error) for i, (t, _) in enumerate(kept)]
    for (a, x), (b, y) in combinations(lower, 2):
        if any(x*(b-t)+y*(t-a) > (v+error)*(b-a) for t, v in kept if a <= t <= b):
            return None
    hi = min(v+error+Q((horizon-b)*(v+error-x), b-a) for a, x in lower for b, v in kept if b > a)
    return lower[-1][1], hi


def exhaustive_controls():
    checked = 0
    clocks = ((0, 1, 3, 10), (0, 2, 9, 10), (2, 4, 5, 6))
    for times, values, error in product(clocks, product(range(-1, 2), repeat=4), (0, 1)):
        readings = dict(zip(times, values, strict=True))
        final = -values[0]
        row = forecast(readings, error, 12, (0, 2), final)
        for budget in (0, 2):
            possibilities = [bound for n in range(budget+1) for omit in combinations(times, n)
                             if (bound := brute_interval(readings, omit, 12, error)) is not None]
            reported = row["by_budget"][str(budget)]
            if possibilities:
                lo = min(a for a, _ in possibilities)
                hi = max(b for _, b in possibilities)
                need(tuple(map(Q, reported["oriented_endpoint_range_uV"])) == (lo, hi), "toy exhaustive endpoint agreement")
                match = any(a <= final+error and b >= final-error for a, b in possibilities)
                need((reported["status"] == "covered") == match, "toy exhaustive match flag")
            else:
                need(reported["status"] == "prefix_excluded", "toy exhaustive exclusion")
            checked += 1
    return checked


def audit(plan, prior, source, baseline, saved, marker):
    need(all(saved[key] == value for key, value in marker.items()), "same captured method marker")
    budgets = plan["discard_budgets"]
    horizon, error, target = prior["reference_s"], plan["reading_halfwidth_mV"]*1000, prior["maximum_midpoint_error_mV"]*1000
    grid = list(product(plan["prefix_end_s"], plan["strides_s"], plan["early_window_s"]))
    designs = []
    for (delay, stride, early), summary in zip(grid, saved["designs"], strict=True):
        clock = [t for t in range(delay+1) if t <= early or t % stride == 0]
        need(clock[-1] == delay and (delay, stride, early, len(clock)) == tuple(summary[k]
             for k in ("prefix_s", "stride_s", "early_window_s", "reads")), "literal registered physical sample times")
        designs.append((delay, clock, {str(k): Counter() for k in budgets}))
    counts = Counter()
    for (address, all_readings, final), before, found in zip(admitted_rests(prior, source), baseline["rests"], saved["rests"], strict=True):
        need(all(before[k] == found[k] == v for k, v in address.items())
             and found["oriented_final_reading_uV"] == before["oriented_final_reading_uV"] == final, "same source member and held-out value")
        dense = {row["prefix_s"]: row["by_budget"] for row in before["forecasts"]}
        for (delay, times, summary), case in zip(designs, found["cases"], strict=True):
            check_case(case, {t: all_readings[t] for t in times}, error, horizon, budgets, final, counts)
            for k, arm in case["by_budget"].items():
                summary[k].update(tallies(arm, dense[delay][k], target))
        counts["rest_histories_checked"] += 1
    need(counts["rest_histories_checked"] == 200 and all(score == design["scores"] for (_, _, score), design in
         zip(designs, saved["designs"], strict=True)), "verified complete cohort and summaries")
    counts["irregular_clock_toy_roles"] = exhaustive_controls()
    return {"status": "PASS", **counts}
