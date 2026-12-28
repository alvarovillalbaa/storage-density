"""Independently parse source channels and check exact resistance corridors."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
from itertools import accumulate, combinations, pairwise

from run_temperature import SUPPORTS, admit, bind, encode, parent, recorded, require
from audit_envelope import at
from temperature import COVARIATES, FITS


def literal(source, old, cutoff):
    steps = {int(step): Q(rate) for rate, step in old["step_by_ampere"].items()}
    output, contacts = {}, {}
    path = parent.parent.SOURCE / "source"
    for spec in source[0]["files"]:
        name = spec["filename"]
        cell = name.removeprefix("LGM50_cell").removesuffix(".csv")
        data = defaultdict(list)
        with (path / name).open(newline="") as stream:
            raw = csv.reader(stream, strict=True)
            for _ in range(13):
                next(raw)
            header = next(raw)
            qualifiers = [header.index(k) for k in ("Step", "Md")]
            indices = [header.index(k) for k in ("Test Time [s]", "Current [A]", "Voltage [V]",
                                                 "Temperature Cell [degC]", "Temperature Chamber [degC]")]
            for row in raw:
                step, status = int(row[qualifiers[0]]), row[qualifiers[1]]
                if step in steps:
                    require(status == "D", "literal discharge mode")
                    data[steps[step]].append(tuple(Q(row[i]) for i in indices))
        output[cell], contacts[cell] = {}, {}
        for k, records in data.items():
            delta = [(b[0] - a[0]) * (a[1] + b[1]) / 7200 for a, b in pairwise(records)]
            require(delta and min(delta) > 0, "literal passed-charge clock")
            axis = tuple(accumulate(delta, initial=Q(0)))
            volts, tc, chamber = zip(*(r[2:] for r in records), strict=True)
            require(volts[0] > cutoff, "discharge begins above threshold")
            i = next(i for i, v in enumerate(volts) if v <= cutoff)
            contact = ((volts[i - 1] - cutoff) * axis[i] + (cutoff - volts[i]) * axis[i - 1]) / (volts[i - 1] - volts[i])
            contacts[cell][k] = contact
            output[cell][k] = (axis, volts, tc, chamber)
    return output, contacts


def literal_grid(records, rates, contacts, end, partial):
    aligned = []
    for key in rates:
        axis, *signals = records[key]
        if end:
            aligned.append((tuple(axis[-1] - q for q in reversed(axis)), *(tuple(reversed(s)) for s in signals)))
        else:
            aligned.append(records[key])
    low, high = Q(0), min(a[0][-1] for a in aligned)
    if partial:
        if end:
            low = max(records[r][0][-1] - contacts[r] for r in rates)
        else:
            high = min(contacts.values())
    grid = sorted({low, high, *(x for axis, *_ in aligned for x in axis if low <= x <= high)})
    readings = []
    for q in grid:
        voltage, cell, chamber = zip(*(tuple(at((axis, signal), q) for signal in signals)
                                        for axis, *signals in aligned), strict=True)
        readings.append((voltage, cell, tuple(t - z for t, z in zip(cell, chamber, strict=True))))
    return grid, readings


def precompute(readings, rates, signal):
    pairs = [(i, j, rates[j] - rates[i]) for i, j in combinations(range(len(rates)), 2)]
    widths = tuple(2 / gap for _, _, gap in pairs)
    return widths, [tuple(((v[i] - v[j]) / gap, (t[j] - t[i]) / gap) for i, j, gap in pairs)
                    for v, *temps in readings for t in [temps[signal]]]


def signs(rows, widths, beta, error):
    # All active lower constraints must remain below all active upper constraints.
    radii = [error * width for width in widths]
    compatible, increasing, decreasing = False, False, False
    for group in rows:
        for point in group:
            terms = [(a + b * beta, b) for a, b in point]
            lows = [(Q(0), Q(0))] + [(p - z, slope) for (p, slope), z in zip(terms, radii, strict=True)]
            highs = [(p + z, slope) for (p, slope), z in zip(terms, radii, strict=True)]
            low = max(x for x, _ in lows)
            high = min(x for x, _ in highs)
            require(low <= high, "voltage envelope feasible at every knot")
            if low == high:
                compatible = True
                left = [s for x, s in lows if x == low]
                right = [s for x, s in highs if x == high]
                increasing |= max(left) >= min(right)
                decreasing |= min(left) <= max(right)
    return compatible, increasing, decreasing


def verify_card(model, rows, widths, box, target):
    none = Q(model["zero_coefficient_error_V"])
    active, _, _ = signs(rows, widths, Q(0), none)
    require(none == 0 or active, "fixed no-correction bound is tight")
    require(Q(model["free"]["residual_V"]) <= Q(model["bounded"]["residual_V"]) <= none,
            "nested coefficient freedom")
    for kind in FITS:
        card = model[kind]
        beta, error = Q(card["beta_V_per_K"]), Q(card["residual_V"])
        require(error >= 0 and card["meets_target"] == (error <= target)
                and (kind == "free" or abs(beta) <= box), "state diagnostic budget and coefficient scope")
        active, inc, dec = signs(rows, widths, beta, error)
        # A nonnegative supporting derivative excludes improvement by moving right,
        # and a nonpositive one excludes improvement by moving left.
        need_right = kind == "free" or beta < box
        need_left = kind == "free" or beta > -box
        require(error == 0 or (active and (inc or not need_right) and (dec or not need_left)),
                "active corridors certify minimum in every allowed direction")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    plan, old, source, previous, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    saved = recorded(marker, args.study_sha256)
    require(saved["study"] == marker["study"] and saved["freeze_sha256"] == args.freeze_sha256, "same study")
    data, contacts = literal(source, old, Q(plan["cutoff_V"]))
    rates = tuple(map(Q, saved["nominal_rates_A"]))
    require(rates == tuple(sorted(map(Q, old["step_by_ampere"]))), "same four currents")
    intervals = 0
    for r in previous["source_traces"]:
        axis = data[r["cell"]][Q(r["current_A"])][0]
        require(len(axis) - 1 == r["intervals"] and axis[-1] == Q(r["Ah"]), "same charge profile")
        intervals += len(axis) - 1
    for cell, pair in contacts.items():
        require(pair == {Q(k): Q(q) for k, q in saved["first_3V_contacts_Ah"][cell].items()}, "literal 3 V contacts")
    knots = fits = 0
    box, target = Q(plan["diagnostic_coefficient_limit_V_per_K"]), Q(plan["target_error_V"])
    for role in ("start", "end"):
        for support in SUPPORTS:
            card = saved["results"][role][support]
            group = defaultdict(list)
            for name, records in data.items():
                grid, readings = literal_grid(records, rates, contacts[name], role == "end", support == "until_3V")
                knots += len(grid)
                found = card["per_cell"][name]
                require(found["knots"] == len(grid) and list(map(Q, found["coordinate_bounds_Ah"])) == [grid[0], grid[-1]],
                        "native common charge window")
                for i, source_name in enumerate(COVARIATES):
                    widths, terms = precompute(readings, rates, i)
                    model = found["models"][source_name]
                    verify_card(model, [terms], widths, box, target)
                    if support == "full":
                        require(model["zero_coefficient_error_V"] == previous["cells"][name][role]["variable_R_minimum_error_V"],
                                "no-correction envelope parity")
                    fits += 1
                    group[source_name].append(terms)
            for name, terms in group.items():
                verify_card(card["shared_coefficient"][name], terms, widths, box, target)
                fits += 1
    print(encode({"status": "PASS", "study_sha256": args.study_sha256, "temperature_profiles_checked": 12,
                  "first_voltage_contacts_checked": 12, "source_intervals_checked": intervals,
                  "merged_knots_checked_across_supports": knots, "optimal_fits_checked": 2 * fits,
                  "no_correction_fit_checks": fits}).decode(), end="")


if __name__ == "__main__":
    main()
