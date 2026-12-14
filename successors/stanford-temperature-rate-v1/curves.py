"""Exact scalar and matched-charge predictors for crossed discharge conditions."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import accumulate
from pathlib import Path
import sys
from typing import NamedTuple

PROFILE_KERNEL = Path(__file__).resolve().parents[1] / "m50-rate-transfer-v1"
sys.path.insert(0, str(PROFILE_KERNEL))
try:
    from voltage_profile import cutoff_error, knots, Profile
finally:
    sys.path.pop(0)


class Chord(NamedTuple):
    profile: Profile
    prefix: tuple

    @classmethod
    def make(cls, charges, volts):
        profile = Profile(tuple(charges), tuple(volts))
        prefix = tuple(accumulate(((b - a) * (x + y) / 2 for a, b, x, y in profile.intervals()), initial=Q(0)))
        return cls(profile, prefix)

    def crossing(self, cutoff):
        return self.profile.crossing(cutoff)

    def work(self, q):
        ordinate = self.profile.at(q)
        i = bisect_right(self.profile.charge, q) - 1
        return self.prefix[i] + (q - self.profile.charge[i]) * (self.profile.volts[i] + ordinate) / 2


class SumCurve(NamedTuple):
    profile: Profile
    contributors: tuple

    @classmethod
    def make(cls, reference, cold, fast):
        shapes = (reference.profile, cold.profile, fast.profile)
        domain = knots(shapes, min(p.charge[-1] for p in shapes))
        values = tuple(cold.profile.at(q) + fast.profile.at(q) - reference.profile.at(q) for q in domain)
        return cls(Profile(domain, values), (reference, cold, fast))

    def crossing(self, cutoff):
        return self.profile.crossing(cutoff)

    def work(self, q):
        reference, cold, fast = self.contributors
        return cold.work(q) + fast.work(q) - reference.work(q)


def energy(curve, cutoff):
    status, q = curve.crossing(cutoff)
    return {"status": status, "stop_Ah": q, "energy_Wh": None if q is None else curve.work(q),
            "right_censored_work_Wh": None if q is not None else curve.work(curve.profile.charge[-1])}


def interval(curve, cutoff, radius):
    extreme = [energy(curve, cutoff + sign * radius)["energy_Wh"] for sign in (1, -1)]
    if None in extreme:
        return None
    if extreme[0] > extreme[1]:
        raise ValueError("nonincreasing first-crossing energy with cutoff")
    return extreme


def scalar(corners):
    ref, cold, fast, query = corners
    if None in corners:
        return {"status": "censored"}
    add = cold + fast - ref
    mult = cold * fast / ref if ref else None
    return {"status": "complete", "additive_raw_Wh": add, "additive_clipped_Wh": max(Q(0), add),
            "multiplicative_Wh": mult, "actual_minus_additive_raw_Wh": query - add,
            "actual_minus_multiplicative_Wh": None if mult is None else query - mult}


def residual_intervals(ranges):
    if None in ranges:
        return {"status": "censored"}
    (r0, r1), (c0, c1), (h0, h1), (t0, t1) = ranges
    return {"status": "bounded", "actual_minus_additive_raw_Wh": [t0 - c1 - h1 + r0, t1 - c0 - h0 + r1],
            "actual_minus_multiplicative_Wh": [t0 - c1 * h1 / r0, t1 - c0 * h0 / r1] if r0 else None}


def compare(reference, cold, fast, observed, predicted, cutoff, radius):
    profiles = (reference, cold, fast, observed)
    measured = [energy(p, cutoff) for p in profiles]
    actual = measured[-1]["energy_Wh"]
    point = scalar([z["energy_Wh"] for z in measured])
    band = residual_intervals([interval(p, cutoff, radius) for p in profiles])
    curve = cutoff_error(predicted, observed, cutoff)
    if curve["predicted_Wh"] is None:
        curve["right_censored_work_Wh"] = predicted.work(predicted.profile.charge[-1])
    errors = {
        "additive": None if point["status"] != "complete" else abs(point["additive_clipped_Wh"] - actual),
        "multiplicative": None if point.get("multiplicative_Wh") is None else abs(point["multiplicative_Wh"] - actual),
        "voltage_curve": None if "signed_Wh" not in curve else abs(curve["signed_Wh"]),
    }
    for key in ("actual_minus_additive_raw_Wh", "actual_minus_multiplicative_Wh"):
        if band.get(key) is not None and point.get(key) is not None and not band[key][0] <= point[key] <= band[key][1]:
            raise ValueError("nominal residual lies inside cutoff sensitivity range")
    return {"source_corners": measured, "scalar": point, "offset_sensitivity": band,
            "voltage_curve": curve, "absolute_errors_Wh": errors}
