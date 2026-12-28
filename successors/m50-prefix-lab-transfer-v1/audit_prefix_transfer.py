"""Check every source stop and forecast with independent exact arithmetic."""

import argparse
from fractions import Fraction as Q
from itertools import accumulate, pairwise, product

from run_prefix_transfer import (
    COMPARISONS, LABS, MODELS, admit, bind, encode, read_sources, recorded, require, summarize,
)


def simpson(a, b, share):
    t0, v0, i0 = a
    t1, v1, i1 = b

    def power(w):
        return ((1 - w) * v0 + w * v1) * ((1 - w) * i0 + w * i1)

    return (t1 - t0) * share * (power(0) + 4 * power(share / 2) + power(share)) / 21600


def first_stops(trace, levels):
    edges = tuple(pairwise(trace))
    last = trace[-1][0] - trace[0][0]
    charge_seconds = sum((b[0] - a[0]) * ((a[2] + b[2]) / 2) for a, b in edges)
    prefix = tuple(accumulate((simpson(a, b, Q(1)) for a, b in edges), initial=Q(0)))
    points = {}
    for level in levels:
        j = next((i for i, (_, v, _) in enumerate(trace) if v <= level), None)
        if j is None:
            sample = {"status": "right_censored", "seconds": last, "work_Wh": None}
        elif j == 0:
            sample = {"status": "at_start", "seconds": Q(0), "work_Wh": (Q(0),) * 3}
        else:
            a, b = edges[j - 1]
            part = (a[1] - level) / (a[1] - b[1])
            elapsed = (1 - part) * a[0] + part * b[0] - trace[0][0]
            work = prefix[j - 1] + simpson(a, b, part)
            require(prefix[j - 1] <= work <= prefix[j], "partial work lies in the measured sample bracket")
            sample = {"status": "bracketed", "seconds": elapsed, "work_Wh": (prefix[j - 1], work, prefix[j])}
        points[str(level)] = sample
    return {"samples": len(trace), "mean_current_A": charge_seconds / last, "stops": points}


def middle(values):
    data = sorted(values)
    return (data[(len(data) - 1) // 2] + data[len(data) // 2]) / 2


def bracket(table, level):
    item = table[level]["work_Wh"]
    return None if item is None else tuple(map(Q, item))


def independent_predictions(target, donors, high, anchor, level):
    first, pivot = bracket(target, high), bracket(target, anchor)
    points = {k: [] for k in MODELS}
    for table in donors:
        forecast = bracket(table, level)
        if forecast is None:
            continue
        points["absolute"].append(forecast)
        early, end = bracket(table, high), bracket(table, anchor)
        if pivot is None or end is None:
            continue
        excess = [max(Q(0), x - y) for x, y in product(forecast[::2], end[::2])]
        tail = forecast[1] - end[1]
        points["prefix_shift"].append((pivot[0] + min(excess), pivot[1] + tail, pivot[2] + max(excess)))
        if first is None or early is None:
            continue
        numerator = [x - y for x, y in product(pivot[::2], first[::2])]
        denominator = [x - y for x, y in product(end[::2], early[::2])]
        if min(numerator) <= 0 or min(denominator) <= 0:
            continue
        possibilities = [u + e * a / b for u, e, a, b in product(pivot[::2], excess, numerator, denominator)]
        model = pivot[1] + tail * (pivot[1] - first[1]) / (end[1] - early[1])
        points["prefix_scale"].append((min(possibilities), model, max(possibilities)))
    return {arm: tuple(middle(column) for column in zip(*values, strict=True)) if len(values) == len(donors) else None
            for arm, values in points.items()}


def audit(inputs, marker, saved):
    parent, stanford, reference, rate, window, cutoffs = inputs
    source = read_sources(parent, stanford, reference)
    require(all(saved.get(k) == v for k, v in marker.items()) and tuple(map(Q, saved["early_window_V"])) == window
            and tuple(map(Q, saved["evaluation_cutoffs_V"])) == cutoffs, "exact study identity and evaluation levels")
    stops = {lab: {c: first_stops(trace, window + cutoffs) for c, trace in cells.items()} for lab, cells in source.items()}
    require(encode(stops) == encode(saved["observations"]), "independent full and partial Simpson work")
    forecasts = scored = 0
    case_keys = set()
    high, anchor = map(str, window)
    for r in saved["rows"]:
        name, cell, mode, level = (r[k] for k in ("target_lab", "cell", "comparison", "cutoff_V"))
        require(mode in COMPARISONS and level in set(map(str, cutoffs)), "registered role")
        case_keys.add((name, cell, mode, level))
        donor_lab = name if mode == "same_lab" else next(k for k in LABS if k != name)
        ids = sorted(k for k in stops[donor_lab] if donor_lab != name or k != cell)
        require(donor_lab == r["donor_lab"] and ids == r["donors"] and set(r["models"]) == set(MODELS),
                "complete disjoint permitted donors")
        target = stops[name][cell]["stops"]
        observed = bracket(target, level)
        require(encode(observed) == encode(r["observed_work_Wh"]), "measured target outcome")
        models = independent_predictions({k: target[k] for k in (high, anchor)},
                                         [stops[donor_lab][k]["stops"] for k in ids], high, anchor, level)
        for arm, p in models.items():
            s = r["models"][arm]
            require(encode(p) == encode(s["predicted_work_Wh"]), "independent bounded median forecast")
            forecasts += 1
            if p is None or observed is None:
                require(s["signed_error_Wh"] is None and s["absolute_error_bounds_Wh"] is None, "censored error role")
                continue
            scored += 1
            require(p[0] <= p[1] <= p[2] and Q(s["signed_error_Wh"]) == p[1] - observed[1], "signed error and enclosure")
            extremities = [x - y for x, y in product(p[::2], observed[::2])]
            radius = (Q(0) if min(extremities) <= 0 <= max(extremities) else min(map(abs, extremities)),
                      max(map(abs, extremities)))
            require(tuple(map(Q, s["absolute_error_bounds_Wh"])) == radius, "sampling bracket contrasts")
    require(len(case_keys) == len(saved["rows"]) == 126 and forecasts == 378
            and encode(summarize(saved["rows"], cutoffs)) == encode(saved["summary"]), "complete role census and summaries")
    return {"status": "PASS", "source_samples": sum(len(t) for cells in source.values() for t in cells.values()),
            "source_stops_checked": sum(map(len, source.values())) * (len(window) + len(cutoffs)),
            "cell_cutoff_donor_roles_checked": len(case_keys), "forecasts_checked": forecasts, "forecasts_scored": scored}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    inputs, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    report = audit(inputs, marker, recorded(marker, args.study_sha256))
    print(encode(report | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
