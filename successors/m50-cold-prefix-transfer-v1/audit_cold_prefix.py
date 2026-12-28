"""Rebuild stop energies, donor predictions and paired loss bounds."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import product

from run_cold_prefix import admitted, arguments, bind, encode, recorded, require, traces
from audit_prefix_transfer import first_stops


def midpoint(values):
    ordered = sorted(values)
    n = len(ordered)
    return (ordered[n // 2] + ordered[(n - 1) // 2]) / 2


def predict(tables, cutoff, target_prefix=None, anchor=None):
    values = []
    for table in tables:
        last = table[cutoff]["work_Wh"]
        if last is None:
            return None
        if anchor is None:
            values.append(last)
            continue
        start = table[anchor]["work_Wh"]
        if start is None or target_prefix is None:
            return None
        corners = [p + max(Q(0), q - r) for p, q, r in product(target_prefix[::2], last[::2], start[::2])]
        values.append((min(corners), target_prefix[1] + last[1] - start[1], max(corners)))
    return tuple(midpoint(column) for column in zip(*values, strict=True))


def check_losses(base, shifted, measured):
    """Evaluate endpoints and interior zero-loss vertices on a truth partition."""
    if None in (base, shifted, measured):
        return None
    low, _, high = measured
    candidates = {low, high}
    for first, _, end in (base, shifted):
        candidates.update(x for x in (first, (first + end) / 2, end) if low <= x <= high)
    differences = []
    for truth in candidates:
        corners = [{pair[0], pair[2], *([truth] if pair[0] <= truth <= pair[2] else [])}
                   for pair in (base, shifted)]
        differences.extend(abs(u - truth) - abs(v - truth) for u, v in product(*corners))
    return min(differences), max(differences)


def audit(bound, marker, report):
    plan, _, _, _, _, levels, _ = bound
    require(all(report.get(k) == v for k, v in marker.items()), "same frozen attempt identity")
    observations = defaultdict(dict)
    source = traces(bound)
    for (group, ident), trace in source.items():
        observations[group][ident] = first_stops(trace, levels)
    require(encode(observations) == encode(report["observations"]), "independent Simpson work on every trace and contact")
    roles = set(product(plan["target_temperatures_C"], plan["target_ids"], plan["cutoffs_V"], plan["references"]))
    grouped = defaultdict(list)
    gains = 0
    for row in report["rows"]:
        temperature, ident, cutoff, reference = (row[k] for k in ("temperature_C", "cell", "cutoff_V", "reference"))
        key = temperature, ident, cutoff, reference
        require(key in roles, "each eligible row occurs exactly once")
        roles.remove(key)
        cohort = f"stanford_{temperature}C"
        if reference == "chen_25C":
            donors = {(lab, cell) for lab, cell in source if lab == "chen_25C"}
        else:
            selected = "stanford_25C" if reference == "stanford_25C" else cohort
            donors = {(lab, cell) for lab, cell in source if lab == selected and cell != str(ident)}
        require(len(donors) == (3 if reference == "chen_25C" else 5)
                and set(donors) == {(row["donor_group"], d) for d in row["donors"]}
                and len(donors) == len(row["donors"]), "complete donor set excluding target label")
        target = observations[cohort][str(ident)]["stops"]
        actual = target[cutoff]["work_Wh"]
        require(encode(actual) == encode(row["observed_Wh"]), "recorded actual cutoff work")
        tables = [observations[lab][cell]["stops"] for lab, cell in sorted(donors)]
        base = predict(tables, cutoff)
        base_error = None if base is None or actual is None else base[1] - actual[1]
        expected = {"absolute": {"prediction_Wh": base, "error_Wh": base_error}}
        for anchor in plan["anchors_V"]:
            measured = target[anchor]["work_Wh"]
            shifted = predict(tables, cutoff, measured, anchor)
            gain = check_losses(base, shifted, actual)
            expected[anchor] = {"prediction_Wh": shifted,
                                "error_Wh": None if shifted is None or actual is None else shifted[1] - actual[1],
                                "gain_interval_Wh": gain,
                                "measured_fraction": measured[1] / actual[1] if actual and measured and actual[1] else None}
            gains += gain is not None
        require(encode(expected) == encode(row["forecasts"]), "independent forecasts and shared-target loss bounds")
        grouped[temperature, cutoff, reference].append(expected)
    require(not roles, "complete 180-role roster")
    for entry in report["summary"]:
        key = tuple(entry[k] for k in ("temperature_C", "cutoff_V", "reference"))
        rows = grouped.pop(key)
        require(set(entry["forecasts"]) == set(rows[0]), "all summary arms")
        for model, values in entry["forecasts"].items():
            observed = [r[model]["error_Wh"] for r in rows if r[model]["error_Wh"] is not None]
            n = len(observed)
            exact = n == len(rows)
            expected = {"scored": n, "MAE_Wh": sum(map(abs, observed)) / n if exact else None,
                        "max_error_Wh": max(map(abs, observed)) if exact else None,
                        "mean_signed_error_Wh": sum(observed) / n if exact else None}
            if model != "absolute":
                paired = [r for r in rows if r[model]["gain_interval_Wh"] is not None]
                fractions = sorted(r[model]["measured_fraction"] for r in rows if r[model]["measured_fraction"] is not None)
                effects = [r[model]["gain_interval_Wh"] for r in paired]
                expected.update({"paired": len(paired),
                                 "strict_gains": sum(r["absolute"]["error_Wh"]**2 > r[model]["error_Wh"]**2 for r in paired),
                                 "bracket_gains": sum(left > 0 for left, _ in effects),
                                 "bracket_losses": sum(right < 0 for _, right in effects),
                                 "measured_fraction_range": (fractions[0], fractions[-1]) if fractions else None})
            require(encode(values) == encode(expected), "independent exact summary")
    require(not grouped, "complete summary roster")
    return {"status": "PASS", "traces": len(source), "samples": sum(map(len, source.values())), "contacts": len(source) * len(levels),
            "roles": len(report["rows"]), "forecasts": sum(len(r["forecasts"]) for r in report["rows"]), "bounded_gains": gains,
            "freeze_sha256": marker["freeze_sha256"]}


if __name__ == "__main__":
    args = arguments()
    bound, freeze = bind()
    marker = admitted(freeze, args.freeze_sha256)
    print(encode(audit(bound, marker, recorded(marker, args.study_sha256))).decode(), end="")
