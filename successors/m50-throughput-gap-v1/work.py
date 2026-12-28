"""Integrate voltage profiles in the orientation of increasing available charge."""

from fractions import Fraction as Q
from typing import NamedTuple


class Segment(NamedTuple):
    lo: Q
    hi: Q
    v0: Q
    v1: Q
    correction: Q


def curve(rows, reverse=False):
    ordered = rows[::-1] if reverse else rows
    segments = []
    position = Q(0)
    for left, right in zip(ordered, ordered[1:]):
        dt = (left.test_s - right.test_s if reverse else right.test_s - left.test_s) / 3600
        if not (dt > 0 and left.current > 0 and right.current > 0):
            raise ValueError("strict active clock and positive current")
        length = dt * (left.current + right.current) / 2
        correction = dt * (right.current - left.current) * (right.volts - left.volts) / 12
        segments.append(Segment(position, position + length, left.volts, right.volts, correction))
        position += length
    if not segments:
        raise ValueError("two or more active samples required")
    return segments


def window(segments, lo, hi):
    if not 0 <= lo <= hi <= segments[-1].hi:
        raise ValueError("within recorded throughput")
    work = radius = Q(0)
    for s in segments:
        start, end = max(lo, s.lo), min(hi, s.hi)
        if start < end:
            slope = (s.v1 - s.v0) / (s.hi - s.lo)
            mean_v = s.v0 + slope * ((start + end) / 2 - s.lo)
            work += (end - start) * mean_v
            radius += abs(s.correction)
    return work, radius


def aligned(charge, discharge, anchor, fractions):
    chg, dis = charge[-1].hi, discharge[-1].hi
    shared = min(chg, dis)
    offsets = (chg - shared, dis - shared) if anchor == "top" else (Q(0), Q(0))
    bands = []
    for i, (lo, hi) in enumerate(zip(fractions, fractions[1:])):
        accepted, chg_error = window(charge, offsets[0] + lo * shared, offsets[0] + hi * shared)
        delivered, dis_error = window(discharge, offsets[1] + lo * shared, offsets[1] + hi * shared)
        bands.append({"band": i + 1, "Ah": (hi - lo) * shared, "charge_Wh": accepted,
                      "discharge_Wh": delivered, "gap_Wh": accepted - delivered,
                      "gap_mean_V": (accepted - delivered) / ((hi - lo) * shared),
                      "interpolation_bound_Wh": chg_error + dis_error})
    total_chg, chg_bound = window(charge, offsets[0], offsets[0] + shared)
    total_dis, dis_bound = window(discharge, offsets[1], offsets[1] + shared)
    leftover = (chg - shared, dis - shared)
    intervals = [(0, remaining) if anchor == "top" else (shared, shared + remaining) for remaining in leftover]
    chg_remainder, chg_r_bound = window(charge, *intervals[0])
    dis_remainder, dis_r_bound = window(discharge, *intervals[1])
    if total_chg != sum(r["charge_Wh"] for r in bands) or total_dis != sum(r["discharge_Wh"] for r in bands):
        raise ValueError("bands exactly exhaust matched support")
    return {"shared_Ah": shared, "bands": bands, "shared_gap_Wh": total_chg - total_dis,
            "shared_bound_Wh": chg_bound + dis_bound,
            "unmatched_charge_Wh": chg_remainder, "unmatched_discharge_Wh": dis_remainder,
            "unmatched_gap_Wh": chg_remainder - dis_remainder,
            "unmatched_bound_Wh": chg_r_bound + dis_r_bound}


def additional(high, low):
    fields = ("charge_Wh", "discharge_Wh", "gap_Wh")
    rows = []
    for higher, lower in zip(high["bands"], low["bands"], strict=True):
        deltas = {name: higher[name] - lower[name] for name in fields}
        deltas["interpolation_bound_Wh"] = higher["interpolation_bound_Wh"] + lower["interpolation_bound_Wh"]
        hi_v, lo_v = higher["gap_mean_V"], lower["gap_mean_V"]
        hi_ah, lo_ah = higher["Ah"], lower["Ah"]
        deltas["mean_voltage_term_Wh"] = (hi_v - lo_v) * (hi_ah + lo_ah) / 2
        deltas["bandwidth_term_Wh"] = (hi_ah - lo_ah) * (hi_v + lo_v) / 2
        if deltas["mean_voltage_term_Wh"] + deltas["bandwidth_term_Wh"] != deltas["gap_Wh"]:
            raise ValueError("symmetric voltage and throughput decomposition")
        rows.append(deltas)
    total = high["shared_gap_Wh"] - low["shared_gap_Wh"]
    total_bound = high["shared_bound_Wh"] + low["shared_bound_Wh"]
    if total != sum(r["gap_Wh"] for r in rows):
        raise ValueError("additional gap closes")
    bottom = rows[0]["gap_Wh"]
    contrast = bottom - total / 5
    radius = rows[0]["interpolation_bound_Wh"] + total_bound / 5
    sign = "above" if contrast > radius else "below" if contrast < -radius else "unresolved"
    return {"bands": rows, "shared_additional_gap_Wh": total, "shared_interpolation_bound_Wh": total_bound,
            "bottom_fifth_share": bottom / total if total > total_bound else None,
            "bottom_fifth_excess_Wh": contrast, "bottom_fifth_excess_bound_Wh": radius,
            "bottom_fifth_vs_uniform": sign,
            "middle_three_fifths_Wh": sum(r["gap_Wh"] for r in rows[1:4]),
            "change_in_unmatched_gap_Wh": high["unmatched_gap_Wh"] - low["unmatched_gap_Wh"]}
