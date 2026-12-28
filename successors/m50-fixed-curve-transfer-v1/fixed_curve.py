"""Exact predictions and support for fixed monotone piecewise-linear curves."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import pairwise


def train_knots(coordinates, rows, halfwidth, rate):
    curves = {}
    for delay in sorted({row["delay_s"] for row in rows}):
        readings = [(x, row["voltage_mV"]) for x, row in zip(coordinates, rows, strict=True)
                    if row["delay_s"] == delay]
        curves[delay] = [(x, max(v - halfwidth - rate * max(x - q, 0) for q, v in readings))
                         for x in sorted({q for q, _ in readings})]
        if len(curves[delay]) < 2:
            raise ValueError("Each fitted curve needs a nonzero charge domain")
    return curves


def predict(knots, q):
    if not knots[0][0] <= q <= knots[-1][0]:
        raise ValueError("Charge is outside the fitted support")
    if q == knots[-1][0]:
        return knots[-1][1]
    i = bisect_right(knots, q, key=lambda pair: pair[0]) - 1
    x, a = knots[i]
    y, b = knots[i + 1]
    return a + (b - a) * (q - x) / (y - x)


def intersection(a, b):
    left, right = max(a[0], b[0]), min(a[1], b[1])
    return (left, right) if left <= right else None


def inverse(knots, low, high):
    found = []
    for (x, a), (y, b) in pairwise(knots):
        overlap = intersection((b, a), (low, high))
        if overlap is None:
            continue
        if a == b:
            found.extend((x, y))
        else:
            found.extend(x + (y - x) * (a - v) / (a - b) for v in overlap)
    return (min(found), max(found)) if found else None


def design_support(curves, test, anchors, cap):
    domain = (max(k[0][0] for k in curves.values()), min(k[-1][0] for k in curves.values()))
    origin = max(anchors) - cap, min(anchors) + cap
    predictions = {}
    for label, (current, _) in test.items():
        extent = (origin[0] + current[0], origin[1] + current[1])
        inside = intersection(extent, domain)
        status = "outside" if inside is None else "full" if inside == extent else "partial"
        bands = {str(delay): (predict(curve, inside[1]), predict(curve, inside[0]))
                 for delay, curve in curves.items()} if inside is not None else {}
        predictions[label] = {"charge_extent_mAh": extent, "supported_charge_mAh": inside,
                              "support": status, "voltage_bands_mV": bands}
    return domain, predictions


def fit_offsets(curves, test, anchors, cap, allowance):
    ranges = {}
    domain = (max(k[0][0] for k in curves.values()), min(k[-1][0] for k in curves.values()))
    for label, ((q_lo, q_hi), voltages) in test.items():
        charge = domain
        if allowance is not None:
            for delay, v in voltages.items():
                band = inverse(curves[delay], v - allowance, v + allowance)
                charge = intersection(charge, band) if band is not None else None
                if charge is None:
                    return None
        ranges[label] = (charge, (charge[0] - q_hi, charge[1] - q_lo))
    highest_lower = max(max(anchors), *(orig[0] for _, orig in ranges.values()))
    lowest_upper = min(min(anchors), *(orig[1] for _, orig in ranges.values()))
    if highest_lower - lowest_upper > cap:
        return None
    base = highest_lower - cap
    fit = {}
    for label, (charge, orig) in ranges.items():
        offset = max(base, orig[0])
        q = max(charge[0], offset + test[label][0][0])
        fit[label] = {"offset_mAh": offset, "charge_mAh": q}
    return fit


def minimum_error(curves, test, anchors, span, maximum, tolerance):
    if fit_offsets(curves, test, anchors, span, None) is None:
        return {"status": "outside_joint_support"}
    low, high = Q(0), maximum
    fit = fit_offsets(curves, test, anchors, span, low)
    if fit is not None:
        return {"status": "feasible", "halfwidth_mV": [low, low], "witness": fit}
    fit = fit_offsets(curves, test, anchors, span, high)
    if fit is None:
        return {"status": "outside_voltage_budget", "excluded_halfwidth_mV": high}
    while high - low > tolerance:
        mid = (high + low) / 2
        found = fit_offsets(curves, test, anchors, span, mid)
        if found is None:
            low = mid
        else:
            high, fit = mid, found
    return {"status": "feasible", "halfwidth_mV": [low, high], "witness": fit}
