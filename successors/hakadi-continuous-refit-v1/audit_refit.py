"""Verify fixed-alignment minimax certificates from literal source curves."""

from fractions import Fraction as Q
from itertools import pairwise

from audit_continuous import literal_curves, midpoint_pieces
from audit_pulse import linear
from run_continuous import digest, encoded, load, parameters, require


def source_values(role, q):
    a, b, pulse, shift = role
    voltage = linear(a[0], a[1], q+shift)-linear(b[0], b[1], q+shift)
    current = linear(b[0], b[2], q+shift)-linear(a[0], a[2], q+shift)
    return voltage, current*linear(*pulse, q)


def dual_bound(terms, roles, supports, baselines, mode):
    value = gradient = total_weight = Q(0)
    require(1 <= len(terms) <= 2, "one or two active lower lines")
    for key, raw_weight in terms:
        weight = Q(raw_weight)
        require(weight > 0, "positive lower certificate weight")
        total_weight += weight
        if key == [0] or key == (0,):
            continue
        cell, i, j, k, sign = key
        require(1 <= cell <= len(supports) and 0 <= i < j < k < len(supports[cell-1])
                and sign in (-1, 1), "ordered signed charge contrast")
        qs = [supports[cell-1][x] for x in (i, j, k)]
        left, middle, right = qs
        w = ((middle-right)/(right-left), Q(1), (left-middle)/(right-left))
        voltage, pulse = zip(*(source_values(roles[cell-1], q) for q in qs), strict=True)
        factor = sign*weight/2
        value += factor*sum(s*y for s, y in zip(w, voltage, strict=True)) - weight*baselines[cell-1][1]
        gradient -= factor*sum(s*y for s, y in zip(w, pulse, strict=True))
    require(total_weight == 1 and (mode == "zero" or gradient >= 0),
            "lower line uniform for the admitted gain")
    return value


def checked_maximum(anchors, role, witness):
    fit = parameters(witness["fit"])
    slow, fast, pulse, shift = role
    require(fit[0] >= 0 and fit[1] == shift, "admissible gain and frozen shift")
    a, b = anchors[0], anchors[-1]
    best = None
    pieces = 0
    for candidates, _ in midpoint_pieces(a, b, a, slow, fast, pulse, fit):
        pieces += 1
        for q, residual in candidates:
            if best is None or (abs(residual), -q) > (abs(best[1]), -best[0]):
                best = (q, residual)
    require(best is not None, "continuous witness support")
    q, residual = best
    result = {"fit": witness["fit"], "absolute_V": abs(residual), "signed_V": residual,
              "charge_Ah": q, "pieces": pieces}
    require(encoded(witness) == encoded(result), "same literal continuous extremum")
    return abs(residual), pieces


def audit_fit(plan, anchors, roles, fit, mode, baselines, seeds):
    supports = [list(map(Q, qs)) for qs in fit["supports_Ah"]]
    require(len(supports) == len(roles) == len(fit["witnesses"]), "complete certificate roster")
    for qs, seed in zip(supports, seeds, strict=True):
        require(qs == sorted(set(qs)) and qs[0] == anchors[0] and qs[-1] == anchors[-1]
                and set(seed) <= set(qs), "registered ordered charge support and seed")
    gains = [Q(w["fit"]["gain"]) for w in fit["witnesses"]]
    require(len(set(gains)) == 1 and (mode != "zero" or gains == [Q(0)]), "correct gain coupling")
    maxima, pieces = zip(*(checked_maximum(anchors, role, witness)
                           for role, witness in zip(roles, fit["witnesses"], strict=True)), strict=True)
    upper = max(Q(0), *(value-b[0] for value, b in zip(maxima, baselines, strict=True)))
    lower = dual_bound(fit["dual"], roles, supports, baselines, mode)
    require([lower, upper] == list(map(Q, fit["minimum_V"])) and 0 <= lower <= upper,
            "verified continuous optimum enclosure")
    history = fit["history"]
    target = Q(plan["common_width_V"] if mode == "common" else plan["separate_width_V"])
    reason = fit["stopped"]
    require((reason == "target" and upper-lower <= target)
            or (reason == "round_budget" and len(history) == plan["maximum_rounds_per_fit"] and upper-lower > target)
            or (reason == "no_new_support" and len(history) < plan["maximum_rounds_per_fit"] and upper-lower > target),
            "registered stop status")
    require(1 <= len(history) <= plan["maximum_rounds_per_fit"]
            and history[0]["supports"] == [len(set(seed)) for seed in seeds]
            and history[-1]["supports"] == list(map(len, supports))
            and history[-1]["minimum_V"] == fit["minimum_V"], "refinement start and result")
    for a, b in pairwise(history):
        lo, hi = map(Q, a["minimum_V"])
        later_lo, later_hi = map(Q, b["minimum_V"])
        changes = [r-l for l, r in zip(a["supports"], b["supports"], strict=True)]
        require(lo <= later_lo <= later_hi <= hi and hi-lo > target
                and any(changes) and all(dx in (0, 1) for dx in changes), "monotone refinement")
    return sum(pieces), len(fit["dual"])


def audit(plan, affine, context, source, archived, previous, marker, path, read_inputs):
    result = load(path)
    ceiling = Q(affine["comparison_residual_V"])
    require(all(result[k] == v for k, v in marker.items()) and Q(result["threshold_V"]) == ceiling
            and set(result["windows"]) == set(affine["response_windows"]), "same study and window roster")
    counts = {"witnesses": 0, "certificates": 0, "quadratic_pieces": 0, "dual_terms": 0}
    fixed = (Q(0), Q(0))
    for window, anchors, roles in read_inputs(affine, context, source, archived, literal_curves):
        outcome = result["windows"][window]
        cells = list(map(str, affine["cells"]))
        require(set(outcome["cellwise"]) == set(cells), "both cellwise fits")
        common_seeds = []
        baselines = []
        for cell, role in zip(cells, roles, strict=True):
            fits = outcome["cellwise"][cell]
            require(set(fits) == {"zero", "separate"}, "both cellwise modes")
            seed = [*anchors, *(Q(r["worst_charge_Ah"]) for r in previous["cells"][cell].values())]
            for mode in ("zero", "separate"):
                pieces, terms = audit_fit(plan, anchors, [role], fits[mode], mode, [fixed], [seed])
                lo, hi = map(Q, fits[mode]["minimum_V"])
                status = "attained" if hi <= ceiling else "excluded" if lo > ceiling else "unresolved"
                require(status == fits[mode]["threshold"], "verified threshold result")
                counts["witnesses"] += 1
                counts["certificates"] += 1
                counts["quadratic_pieces"] += pieces
                counts["dual_terms"] += terms
            common_seeds.append([Q(q) for mode in ("zero", "separate") for q in fits[mode]["supports_Ah"][0]])
            baselines.append(tuple(map(Q, fits["separate"]["minimum_V"])))
        pieces, terms = audit_fit(plan, anchors, roles, outcome["common"], "common", baselines, common_seeds)
        counts["witnesses"] += len(roles)
        counts["certificates"] += 1
        counts["quadratic_pieces"] += pieces
        counts["dual_terms"] += terms
    return {"status": "PASS", "study_sha256": digest(path), **counts}
