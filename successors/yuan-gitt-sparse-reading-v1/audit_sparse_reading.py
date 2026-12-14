"""Verify exact forecast curves and proof-tree coverage with literal chords."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product

from run_sparse_reading import admitted_rests, check_parent, encode, need, scenario, summarize


def verify_curve(points, endpoint, horizon, prefix, error, removed, counts):
    points = [(a, Q(y)) for a, y in points]
    need(points[0][0] == next(t for t in range(len(prefix)) if t not in removed)
         and points[-1] == (horizon, endpoint), "witness covers every retained reading and the forecast endpoint")
    previous = None
    for (a, ya), (b, yb) in zip(points, points[1:]):
        need(a < b and ya <= yb, "ordered monotone curve")
        slope = (yb-ya)/(b-a)
        need(previous is None or previous >= slope, "concave continuation through the endpoint")
        previous = slope
        scale = ya.denominator*yb.denominator
        lhs, rhs = ya.numerator*yb.denominator, yb.numerator*ya.denominator
        denom = (b-a)*scale
        for t in range(a, min(b, len(prefix)-1)+1):
            if t not in removed:
                num = lhs*(b-t)+rhs*(t-a)
                need((prefix[t]-error)*denom <= num <= (prefix[t]+error)*denom, "curve fits literal reading")
                counts["witness_readings_checked"] += 1


def audit_state(card, prefix, error, horizon, removed, counts):
    active = set(range(len(prefix)))-set(removed)
    if "conflict" in card:
        a, t, b = card["conflict"]
        i, j = card["lower_readings"]
        need({i, j, t} <= active and 0 <= i <= a <= t <= b < len(prefix) and 0 <= j <= b and a < b,
             "all obstruction readings survive deletion")
        left, right, cap = prefix[i]-error, prefix[j]-error, prefix[t]+error
        need(left*(b-t)+right*(t-a) > cap*(b-a), "literal chord violates the retained upper reading")
        counts["strict_obstructions_checked"] += 1
        return None, {i, j, t}
    lo, hi = map(Q, card["endpoint_uV"])
    lower_from = card["lower_reading"]
    a, i, b = card["upper_pair"]
    need({lower_from, i, b} <= active and 0 <= i <= a < b < len(prefix), "all lower and upper support readings survive deletion")
    floor, middle = prefix[i]-error, prefix[b]+error
    need(lo == prefix[lower_from]-error and lo <= hi
         and (hi-middle)*(b-a) == (middle-floor)*(horizon-b), "literal lower and upper anchors are sharp")
    verify_curve(card["min_witness"], lo, horizon, prefix, error, removed, counts)
    verify_curve(card["max_witness"], hi, horizon, prefix, error, removed, counts)
    counts["bound_pairs_checked"] += 1
    return (lo, hi), ({lower_from}, {i, b})


def exclude_improvement(nodes, erased, budget, goal, target, counts):
    need(erased in nodes, "proof tree contains every required child")
    interval, supports = nodes[erased]
    counts["proof_nodes_traversed"] += 1
    if interval is not None:
        lo, hi = interval
        need(goal != "feasible", "an alleged impossible prefix has an admissible deletion")
        if goal == "lower":
            need(target <= lo, "no retained feasible prefix attains a lower endpoint")
            supports = supports[0]
        elif goal == "upper":
            need(hi <= target, "no retained feasible prefix attains a higher endpoint")
            supports = supports[1]
        else:
            left, right = target
            need(hi < left or lo > right, "a retained feasible prefix contradicts the alleged held-out miss")
            supports = supports[1] if hi < left else supports[0]
    if len(erased) < budget:
        for t in supports:
            exclude_improvement(nodes, tuple(sorted((*erased, t))), budget, goal, target, counts)


def check_case(row, prefix, error, horizon, budgets, final, counts):
    nodes = {}
    for card in row["states"]:
        erased = tuple(card["removed_s"])
        need(erased not in nodes and erased == tuple(sorted(set(erased))) and len(erased) <= max(budgets)
             and all(0 <= i < len(prefix) for i in erased), "unique bound states use only registered prefix omissions")
        nodes[erased] = audit_state(card, prefix, error, horizon, erased, counts)
    need(set(row["by_budget"]) == set(map(str, budgets)), "all sparse allowances evaluated")
    for k in budgets:
        found = row["by_budget"][str(k)]
        if found["status"] == "prefix_excluded":
            exclude_improvement(nodes, (), k, "feasible", None, counts)
        else:
            lo, hi = map(Q, found["oriented_endpoint_range_uV"])
            for idx, (side, value) in enumerate(zip(("lower", "upper"), (lo, hi), strict=True)):
                erased = tuple(found[f"{side}_removed_s"])
                need(len(erased) <= k and nodes[erased][0] is not None and nodes[erased][0][idx] == value,
                     "published tight endpoint has an attaining mask")
                exclude_improvement(nodes, (), k, side, value, counts)
            observation = final-error, final+error
            mask = found["heldout_removed_s"]
            if found["status"] == "covered":
                need(mask is not None and len(mask) <= k and nodes[tuple(mask)][0] is not None,
                     "held-out compatibility has a feasible deletion mask")
                a, b = nodes[tuple(mask)][0]
                need(a <= observation[1] and b >= observation[0], "literal attainable interval intersects held-out reading")
            else:
                need(found["status"] == "heldout_incompatible" and mask is None, "explicit held-out miss")
                exclude_improvement(nodes, (), k, "coverage", observation, counts)
            need(lo <= hi and Q(found["widened_halfwidth_uV"]) == (hi-lo+2*error)/2, "correct midpoint forecast radius")
        counts["forecast_roles_checked"] += 1


def exhaustive_interval(prefix, error, horizon, removed):
    lower = []
    upper = []
    level = None
    for t, v in enumerate(prefix):
        if t not in removed:
            level = v-error if level is None else max(level, v-error)
            lower.append((t, level))
            upper.append((t, v+error))
    for (a, x), (b, y) in combinations(lower, 2):
        for t, cap in upper:
            if a <= t <= b and x*(b-t)+y*(t-a) > cap*(b-a):
                return None
    high = min(y+Q((horizon-b)*(y-x), b-a) for a, x in lower for b, y in upper if b > a)
    return lower[-1][1], high


def exhaustive_controls():
    checked = 0
    for prefix in product(range(-2, 3), repeat=4):
        for error in (0, 1):
            # Vary the held-out value independently of the shape search.
            final = -prefix[0]
            scenario_result = scenario(prefix, error, 6, (0, 1, 2), final)
            masks = [(n, exhaustive_interval(prefix, error, 6, removed))
                     for n in range(3) for removed in combinations(range(len(prefix)), n)]
            for k, card in scenario_result["by_budget"].items():
                available = [interval for n, interval in masks if n <= int(k) and interval is not None]
                if not available:
                    need(card["status"] == "prefix_excluded", "exact toy exclusion under all deletion masks")
                else:
                    want = min(lo for lo, _ in available), max(hi for _, hi in available)
                    need(tuple(map(Q, card["oriented_endpoint_range_uV"])) == want, "exact toy endpoint interval from exhaustive masks")
                    covered = any(lo <= final+error and hi >= final-error for lo, hi in available)
                    need((card["status"] == "covered") == covered, "exact toy held-out coverage over all compatible masks")
                checked += 1
    return checked


def audit(plan, prior, source, baseline, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()), "original captured study marker")
    counts = Counter()
    error, horizon = plan["reading_halfwidth_mV"]*1000, prior["reference_s"]
    for (address, prefix, final), before, row in zip(admitted_rests(prior, source), baseline["rests"], saved["rests"], strict=True):
        need(all(row[k] == v for k, v in address.items()) and row["oriented_final_reading_uV"] == final, "same observed source")
        original = {x["prefix_s"]: x for x in before["forecasts"] if x["reading_halfwidth_mV"] == plan["reading_halfwidth_mV"]}
        for delay, case in zip(prior["prefix_end_s"], row["forecasts"], strict=True):
            need(case["prefix_s"] == delay, "exact original forecast clock")
            check_parent(case["by_budget"]["0"], original[delay])
            counts["inherited_zero_discard_roles"] += 1
            check_case(case, prefix[:delay+1], error, horizon, plan["maximum_discarded_samples"], final, counts)
        counts["completed_rests_checked"] += 1
    need(counts["completed_rests_checked"] == 200 and saved["summary"] == summarize(saved["rests"], prior["maximum_midpoint_error_mV"]*1000),
         "all cohort summaries follow the verified forecasts")
    counts["exhaustive_toy_roles"] = exhaustive_controls()
    return {"status": "PASS", **counts}
