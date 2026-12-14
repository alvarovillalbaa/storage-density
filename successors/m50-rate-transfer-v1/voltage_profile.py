"""Piecewise-linear voltage on an extracted-charge axis."""

from bisect import bisect_right
from fractions import Fraction as Q
from typing import NamedTuple


class Profile(NamedTuple):
    charge: tuple
    volts: tuple

    def at(self, q):
        if not self.charge[0] <= q <= self.charge[-1]:
            raise ValueError("within observed or prediction support")
        right = bisect_right(self.charge, q)
        if q == self.charge[right - 1]:
            return self.volts[right - 1]
        lo, hi = self.charge[right - 1:right + 1]
        v0, v1 = self.volts[right - 1:right + 1]
        return v0 + (v1 - v0) * (q - lo) / (hi - lo)

    def intervals(self):
        return zip(self.charge, self.charge[1:], self.volts, self.volts[1:])

    def work(self, stop):
        if not self.charge[0] <= stop <= self.charge[-1]:
            raise ValueError("work within profile support")
        total = Q(0)
        for lo, hi, v0, v1 in self.intervals():
            if stop <= hi:
                return total + (stop - lo) * (v0 + self.at(stop)) / 2
            total += (hi - lo) * (v0 + v1) / 2
        return total

    def crossing(self, cutoff):
        if self.volts[0] <= cutoff:
            return "initial_at_or_below", self.charge[0]
        for lo, hi, v0, v1 in self.intervals():
            if v1 <= cutoff:
                return "crossed", lo + (hi - lo) * (v0 - cutoff) / (v0 - v1)
        return "right_censored", None


def knots(profiles, stop):
    return tuple(sorted({stop} | {q for p in profiles for q in p.charge if q < stop}))


def prediction(anchors, donors, target, weight):
    profiles = [p for pair in anchors.values() for p in pair] + list(donors.values())
    domain = knots(profiles, min(p.charge[-1] for p in profiles))
    arms = {name: [] for name in ("own_5A", "local_affine", "donor_mean", "donor_corrected")}
    for q in domain:
        values = {cell: (lo.at(q), hi.at(q)) for cell, (lo, hi) in anchors.items()}
        local = {cell: lo + weight * (hi - lo) for cell, (lo, hi) in values.items()}
        observed = {cell: curve.at(q) for cell, curve in donors.items()}
        mean = sum(observed.values()) / len(observed)
        correction = sum(v - local[cell] for cell, v in observed.items()) / len(observed)
        arms["own_5A"].append(values[target][1])
        arms["local_affine"].append(local[target])
        arms["donor_mean"].append(mean)
        arms["donor_corrected"].append(local[target] + correction)
    return {key: Profile(domain, tuple(values)) for key, values in arms.items()}


def voltage_error(predicted, observed):
    stop = min(predicted.charge[-1], observed.charge[-1])
    domain = knots((predicted, observed), stop)
    errors = [predicted.at(q) - observed.at(q) for q in domain]
    signed = absolute = Q(0)
    for lo, hi, a, b in zip(domain, domain[1:], errors, errors[1:]):
        signed += (hi - lo) * (a + b) / 2
        if a * b < 0:
            absolute += (hi - lo) * (a * a + b * b) / (2 * (abs(a) + abs(b)))
        else:
            absolute += (hi - lo) * abs(a + b) / 2
    assert abs(signed) <= absolute
    return {"shared_Ah": stop, "signed_common_Wh": signed, "MAE_V": absolute / stop,
            "max_absolute_V": max(map(abs, errors)), "knots": len(domain)}


def cutoff_error(predicted, observed, cutoff):
    state, p = predicted.crossing(cutoff)
    truth_state, o = observed.crossing(cutoff)
    result = {"prediction_status": state, "observation_status": truth_state,
              "predicted_Ah": p, "observed_Ah": o,
              "predicted_Wh": None if p is None else predicted.work(p),
              "observed_Wh": None if o is None else observed.work(o)}
    if p is None or o is None:
        return result
    shared = min(p, o)
    common = predicted.work(shared) - observed.work(shared)
    reach = (result["predicted_Wh"] - predicted.work(shared)
             - (result["observed_Wh"] - observed.work(shared)))
    total = result["predicted_Wh"] - result["observed_Wh"]
    assert total == common + reach
    result.update({"signed_Ah": p - o, "signed_Wh": total, "common_voltage_Wh": common,
                   "charge_reach_Wh": reach})
    return result
