"""Audit every threshold cell from literal source rows and running minima."""

import argparse
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate, pairwise

from run_cutoff import COVARIATES, admit, bind, encode, recorded, require
from audit_temperature import literal
from audit_envelope import at
from cutoff_band import ARMS, sqrt_bounds, summary


class History:
    def __init__(self, axis, volts):
        self.axis, self.volts = axis, volts
        self.thresholds = list(accumulate((-v for v in volts), max))
        self.energy = tuple(accumulate(
            ((y - x) * (v + (u - v) / 2) for (x, y), (v, u) in zip(pairwise(axis), pairwise(volts), strict=True)),
            initial=Q(0)
        ))

    def sample(self, v):
        i = bisect_left(self.thresholds, -v)
        if i == len(self.axis):
            return {"status": "right_censored", "Ah": None, "Wh": None}
        if i == 0:
            return {"status": "initial_at_or_below", "Ah": self.axis[0], "Wh": Q(0)}
        a, b = self.axis[i - 1:i + 1]
        u, w = self.volts[i - 1:i + 1]
        fraction = (u - v) / (u - w)
        width = fraction * (b - a)
        return {"status": "crossed", "Ah": a + width, "Wh": self.energy[i - 1] + width * (u + v) / 2}


def independent_models(paths, rates, query, col, beta):
    low, target, high = (paths[k] for k in (rates[0], query, rates[-1]))
    maximum = min(x[0][-1] for x in (low, target, high))
    axis = sorted({maximum, *(q for x in (low, target, high) for q in x[0] if q < maximum)})
    denominator = rates[-1] - rates[0]
    weights = ((rates[-1] - query) / denominator, (query - rates[0]) / denominator)
    base, corrected = [], []
    for q in axis:
        signals = [(at((x[0], x[2]), q), at((x[0], x[3]), q)) for x in (low, target, high)]
        temperatures = [s if col == 0 else s - c for s, c in signals]
        interpolated = sum(w * at((x[0], x[1]), q) for w, x in zip(weights, (low, high), strict=True))
        adjustment = beta * sum(w * (temperatures[1] - t) for w, t in zip(weights, temperatures[::2], strict=True))
        base.append(interpolated)
        corrected.append(interpolated + adjustment)
    return {"observed": History(target[0], target[1]), "zero": History(axis, base), "donor": History(axis, corrected)}


def line_at(line, x):
    return Q(line[0]) + x * Q(line[1])


def verify_comparison(rows, lo, hi, scale):
    spans = rows["work_comparison"]
    signed = rows["signed_error"]["Wh"]
    cursor = lo**2
    for span in spans:
        x, y = map(Q, span["cutoff_V2"])
        require(cursor == x < y <= hi**2, "gap-free squared-voltage partition")
        cursor = y
        if any(line is None for line in signed.values()):
            result = "censored"
        else:
            for sign in (-1, 1):
                endpoints = [line_at(signed["zero"], v) + sign * line_at(signed["donor"], v) for v in (x, y)]
                require(endpoints[0] * endpoints[1] >= 0, "no absolute-error tie in the open subdivision")
            midpoint = (x + y) / 2
            a, b = (abs(line_at(signed[k], midpoint)) for k in ARMS)
            result = "donor" if b < a else "zero" if b > a else "tie"
        require(result == span["lower_absolute_error"], "continuous work error ordering")
        for square in (x, y):
            a, b = (Q(z, scale) for z in sqrt_bounds(square, scale))
            require(a * a <= square <= b * b and b - a <= Q(1, scale), "outward voltage width enclosure")
    require(cursor == hi**2, "comparison covers the whole open interval")


def check_atlas(curves, card, bounds, landmarks, scale, census):
    events = sorted(set(landmarks) | {-v for c in curves.values() for v in c.thresholds if bounds[0] <= -v <= bounds[1]})
    points = {str(v): {k: c.sample(v) for k, c in curves.items()} for v in events}
    require(encode(points) == encode(card["breakpoints"]), "first contact at every exact cutoff event")
    census["breakpoints_checked"] += len(points)
    for (lo, hi), row in zip(pairwise(events), card["open_intervals"], strict=True):
        require(tuple(map(Q, row["cutoff_V"])) == (lo, hi), "same event partition from literal rows")
        # Charge is affine in v and work is affine in v squared on this whole event interval.
        for v in ((2 * lo + hi) / 3, (lo + 2 * hi) / 3):
            direct = {k: trace.sample(v) for k, trace in curves.items()}
            for metric, x in (("Ah", v), ("Wh", v**2)):
                for arm in ARMS:
                    earlier, observed = direct[arm][metric], direct["observed"][metric]
                    expected = None if earlier is None or observed is None else earlier - observed
                    line = row["signed_error"][metric][arm]
                    require((None if line is None else line_at(line, x)) == expected, "direct charge and work interpolation")
        verify_comparison(row, lo, hi, scale)
        census["open_intervals_checked"] += 1
        census["work_order_subintervals"] += len(row["work_comparison"])
    require(encode(summary(card["open_intervals"], points, scale)) == encode(card["summary"]),
            "same outward sums and suprema")


def audit(bound, marker, saved):
    inputs, parent, bounds, landmarks, scale = bound
    plan, old, source, _, previous, rates = inputs
    paths, cutoffs = literal(source, old, Q(plan["cutoff_V"]))
    require(all(saved[k] == v for k, v in marker.items()) and saved["width_units_per_V"] == scale
            and tuple(map(Q, saved["cutoff_band_V"])) == bounds and tuple(map(Q, saved["landmarks_V"])) == landmarks
            and sorted(saved["cells"]) == sorted(paths) == plan["expected_cells"], "frozen study identity and thermal cohort")
    counts = Counter()
    for cell, traces in paths.items():
        require(cutoffs[cell] == {Q(k): Q(value) for k, value in previous["first_3V_contacts_Ah"][cell].items()}
                and set(saved["cells"][cell]) == set(map(str, rates[1:-1])), "source cutoff parity and query roster")
        for query in rates[1:-1]:
            panels = saved["cells"][cell][str(query)]
            require(set(panels) == set(COVARIATES), "both thermal channels")
            for col, (signal, card) in enumerate((k, panels[k]) for k in COVARIATES):
                reference = parent["results"]["start"][signal][cell]
                beta = Q(reference["coefficient_V_per_K"]["donor"])
                require(Q(card["coefficient_V_per_K"]) == beta and card["fit_cells"] == reference["training_cells"]
                        and cell not in card["fit_cells"], "untouched donor coefficient")
                curves = independent_models(traces, rates, query, col, beta)
                require(curves["zero"].axis[-1] == Q(card["prediction_horizon_Ah"])
                        and curves["observed"].axis[-1] == Q(card["measured_horizon_Ah"]), "matched support without extrapolation")
                check_atlas(curves, card, bounds, landmarks, scale, counts)
                counts["cell_current_channel_cases"] += 1
    require(counts["cell_current_channel_cases"] == 12, "complete audit census")
    return {"status": "PASS", "measured_cells": len(paths), "source_discharge_traces": sum(map(len, paths.values())), **counts}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    inputs, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    result = audit(inputs, marker, recorded(marker, args.study_sha256))
    print(encode(result | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
