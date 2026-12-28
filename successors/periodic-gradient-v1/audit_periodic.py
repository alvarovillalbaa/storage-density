"""Recheck threshold transfer and lift geometry with exact rational arithmetic."""

from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction as Q
from itertools import pairwise

from run_periodic import need


def affine_measures(raw):
    knots = [(Q(s), Q(c)) for s, c in raw]
    need(knots[0][0] == 0 and knots[-1][0] == 1, "full finite profile")
    distribution = defaultdict(Q)
    slopes = []
    for (a, c), (b, d) in pairwise(knots):
        length = b - a
        need(length > 0 and 0 <= c <= 1 and 0 <= d <= 1, "admissible rational line segment")
        # A segment assigns its entire length to a uniform composition range
        # or a point mass when the two endpoint compositions are identical.
        distribution[min(c, d), max(c, d)] += length
        slopes.append(((d - c) / length) * (d - c))
    mean = sum((lo + hi) * width / 2 for (lo, hi), width in distribution.items())
    return dict(distribution), mean, sum(slopes)


def check(data, proposals, result, marker):
    need(all(result[k] == v for k, v in marker.items()), "same pinned periodic result")
    source = {v["view_id"]: v for v in data["views"]}
    need(len(source) == 147 and result["views"].keys() == source.keys(), "complete inherited threshold identities")
    for key, row in result["views"].items():
        old = source[key]
        m, w = Q(old["mean"]), Q(old["w"])
        h = (1 - 2 * w * m * (1 - m)) / (m * (1 - m))
        low, high = map(Q, old["critical_interval"])
        p, q = map(Q, row["periodic_critical_interval"])
        need((Q(row["interaction"]), Q(row["mean"]), Q(row["homogeneous_curvature"])) == (w, m, h)
             and row["source_status"] == old["status"] and row["free_critical_interval"] == old["critical_interval"]
             and 4 * p == low and 4 * q == high and 0 <= p <= q,
             "exact fourfold transfer of both threshold endpoints")
        if low == high:
            need(low == max(Q(0), -h), "exact threshold consistent with the first free mode")
        else:
            need(old["status"] == "UNIFORM_AND_REFLECTED_MONOTONE_MINIMA_AT_CRITICAL",
                 "coexistence brackets retain their finite width")

    grid_ids = set()
    counts = Counter()
    for row, old in zip(result["grid"], data["grid"], strict=True):
        key, b = old["view_id"], Q(old["b"])
        m, w = Q(source[key]["mean"]), Q(source[key]["w"])
        need(row["case_id"] == old["case_id"] and row["case_id"] not in grid_ids and row["view_id"] == key
             and Q(row["b"]) == b > 0, "same positive grid stiffness and unique grid identity")
        grid_ids.add(row["case_id"])
        lo, hi = map(Q, source[key]["critical_interval"])
        for boundary, comparison in (("free", b), ("periodic", 4 * b)):
            form = 1 + (comparison - 2 * w) * m * (1 - m)
            sign = "marginal" if form == 0 else "decaying" if form > 0 else "growing"
            verdict = "unresolved_inside_bracket"
            if lo == hi:
                verdict = "uniform_unique" if comparison >= hi else "lower_energy_field"
            elif comparison > hi:
                verdict = "uniform_unique"
            elif comparison < lo or form < 0:
                verdict = "lower_energy_field"
            need(row[f"{boundary}_first_mode"] == sign and row[f"{boundary}_verdict"] == verdict,
                 "correct local and global roles at equivalent free stiffness")
            counts[f"{boundary}_{verdict}"] += 1
        a, c = row["free_verdict"], row["periodic_verdict"]
        counts["new_periodic_uniform_unique"] += c == "uniform_unique" and a != c
        counts["free_lower_energy_to_periodic_uniform_unique"] += c == "uniform_unique" and a == "lower_energy_field"
        counts["free_growing_to_periodic_decaying"] += (
            row["free_first_mode"], row["periodic_first_mode"]) == ("growing", "decaying")
        counts["periodic_decaying_with_lower_energy_field"] += (
            row["periodic_first_mode"], c) == ("decaying", "lower_energy_field")
    need(len(grid_ids) == 1470 and result["counts"] == dict(counts), "complete audited grid statistics")

    pairs = {key: pair for pair in data["pairs"] for key in pair["views"]}
    checked = set()
    segments = 0
    for witness in result["witnesses"]:
        key = witness["view_id"]
        pair = pairs[key]
        need(key not in checked, "each reflected composition included once")
        checked.add(key)
        representative = pair["views"][0]
        free = [(t, Q(c) if key == representative else 1 - Q(c)) for t, c in proposals[representative]["knots"]]
        shape = witness["periodic_knots"]
        need(Q(shape[0][1]) == Q(shape[-1][1]), "periodic seam matches")
        free_distribution, mean, g = affine_measures(free)
        periodic_distribution, mapped_mean, mapped_g = affine_measures(shape)
        need(free_distribution == periodic_distribution and mean == mapped_mean
             == Q(witness["mean"]) == Q(source[key]["mean"]), "exact mass and continuous bulk integral are preserved")
        need(g == Q(pair["lower_witness"]["derivative_integral"]) and mapped_g == Q(witness["derivative_integral"])
             and mapped_g == 4 * g and mapped_g > 0, "gradient energy scales by four")
        need(4 * Q(witness["periodic_lower_stiffness"]) == Q(pair["lower_witness"]["lower"]),
             "same equivalent stiffness for each lower witness")
        segments += len(shape) - 1
    need(checked == pairs.keys() and len(checked) == 20 and segments == 960, "all rational witnesses lifted")
    return {"status": "PASS", "threshold_views": len(source), "grid_roles": len(grid_ids),
            "lifted_witnesses": len(checked), "lifted_segments": segments}


def audit(data, proposals, result, marker):
    report = check(data, proposals, result, marker)
    rejections = []
    for control in ("altered_threshold", "altered_grid_verdict", "broken_periodic_seam"):
        changed = deepcopy(result)
        if control == "altered_threshold":
            first = next(iter(changed["views"].values()))
            first["periodic_critical_interval"][1] = "1"
        elif control == "altered_grid_verdict":
            changed["grid"][0]["periodic_verdict"] = "altered"
        else:
            changed["witnesses"][0]["periodic_knots"][-1][1] = "1"
        try:
            check(data, proposals, changed, marker)
        except ValueError:
            rejections.append(control)
    need(len(rejections) == 3, "incorrect transfers and seam were refused")
    return report | {"rejected_controls": rejections}
