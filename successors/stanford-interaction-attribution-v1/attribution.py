"""Factor the temperature–rate work error and bound both terms' ordering."""

from bisect import bisect_left, bisect_right
from fractions import Fraction
from typing import NamedTuple


class Endpoint(NamedTuple):
    status: str
    charge_Ah: Fraction | None
    energy_Wh: Fraction | None


def endpoint(curve, cutoff):
    status, charge = curve.crossing(cutoff)
    return Endpoint(status, charge, None if charge is None else curve.work(charge))


def product_forecast(values):
    reference, cold, fast, _ = values
    return cold * fast / reference


def product_range(box):
    (r0, r1), (c0, c1), (f0, f1), _ = box
    return c0 * f0 / r1, c1 * f1 / r0


def split(records):
    charges = [record.charge_Ah for record in records]
    if None in charges:
        return {"status": "right_censored"}
    if 0 in charges:
        return {"status": "zero_stop"}
    work = [record.energy_Wh for record in records]
    means = [e / q for q, e in zip(charges, work, strict=True)]
    q, u = charges[-1], means[-1]
    p, v = product_forecast(charges), product_forecast(means)
    reach = (p - q) * (v + u) / 2
    voltage = (v - u) * (p + q) / 2
    total = product_forecast(work) - work[-1]
    if reach + voltage != total or reach - voltage != p * u - q * v:
        raise ValueError("exact closure of both decomposition identities")
    return {"status": "complete", "predicted_charge_Ah": p, "predicted_mean_V": v,
            "observed_mean_V": u, "reach_Wh": reach, "voltage_Wh": voltage,
            "error_Wh": total, "reach_dominates": reach > abs(voltage)}


def mean_range(curve, first, last):
    """Enclose the mean on the entire charge interval, including stop jumps."""
    left, right = first.charge_Ah, last.charge_Ah
    if not 0 < left <= right or not 0 < first.energy_Wh <= last.energy_Wh:
        raise ValueError("positive ordered first-crossing endpoints")
    knots = curve.profile.charge
    interior = knots[bisect_right(knots, left):bisect_left(knots, right)]
    points = (left, *interior, right)
    if all(q * curve.profile.at(q) <= curve.work(q) for q in points):
        return (last.energy_Wh / right, first.energy_Wh / left), "monotone_mean"
    return (first.energy_Wh / right, last.energy_Wh / left), "energy_charge_box"


def dominance_range(curves, endpoints):
    charges = [(a.charge_Ah, b.charge_Ah) for a, b in endpoints]
    if any(None in row for row in charges):
        return {"status": "right_censored"}
    if any(0 in row for row in charges):
        return {"status": "zero_stop"}
    results = [mean_range(c, a, b) for c, (a, b) in zip(curves, endpoints, strict=True)]
    ratios = [(lo / mean_hi, hi / mean_lo)
              for (lo, hi), ((mean_lo, mean_hi), _) in zip(charges, results, strict=True)]
    forecast_lo, forecast_hi = product_range(ratios)
    observed_lo, observed_hi = ratios[-1]
    return {"status": "bounded", "voltage_bound_methods": [r[1] for r in results],
            "mean_V_boxes": [r[0] for r in results], "charge_Ah_boxes": charges,
            "reach_to_voltage_ordering_ratio_box": [forecast_lo / observed_hi, forecast_hi / observed_lo]}


def matched_charge(curves, endpoints):
    charges = [record.charge_Ah for record in endpoints]
    if None in charges:
        return {"status": "right_censored"}
    shared = min(charges)
    if shared == 0:
        return {"status": "zero_stop"}
    means = [curve.work(shared) / shared for curve in curves]
    return {"status": "complete", "shared_Ah": shared, "means_V": means,
            "predicted_minus_observed_V": product_forecast(means) - means[-1]}
