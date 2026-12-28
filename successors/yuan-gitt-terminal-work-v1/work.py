"""Interpolate the work clock against the recorded pulse charge clock."""

from bisect import bisect_left
from fractions import Fraction as Q


def at_charge(rows, query):
    i = bisect_left(rows, query, key=lambda row: Q(row[7]))
    if i == len(rows) or query < Q(rows[0][7]):
        raise ValueError("work query outside the logged pulse")
    right = rows[i]
    b, v = Q(right[7]), Q(right[8])
    if b == query:
        return v, [int(right[0]), int(right[0])]
    left = rows[i - 1]
    a, u = Q(left[7]), Q(left[8])
    if not a < query < b:
        raise ValueError("increasing capacity at interpolation boundary")
    return u + (v - u) * (query - a) / (b - a), [int(left[0]), int(right[0])]


def paired_work(q, charged_Wh, discharged_Wh):
    if not q > 0 or not charged_Wh > 0:
        raise ValueError("positive throughput and charging work required")
    return {
        "matched_mAh": 1000 * q, "charge_mWh": 1000 * charged_Wh, "discharge_mWh": 1000 * discharged_Wh,
        "terminal_work_ratio": discharged_Wh / charged_Wh,
        "mean_voltage_gap_mV": 1000 * (charged_Wh - discharged_Wh) / q,
    }
