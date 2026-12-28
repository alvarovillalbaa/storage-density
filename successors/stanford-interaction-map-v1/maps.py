"""Exact millivolt threshold lookups and cohort-level certificates."""

from bisect import bisect_left
from fractions import Fraction as Q


def first_crossing(chord, millivolts):
    positions = [0]
    profile = chord.profile
    for i, voltage in enumerate(profile.volts[1:], 1):
        if voltage < profile.volts[positions[-1]]:
            positions.append(i)
    levels = [-profile.volts[i] for i in positions]
    result = {}
    for mv in millivolts:
        cutoff = Q(mv, 1000)
        where = bisect_left(levels, -cutoff)
        if where == 0:
            result[mv] = ("initial_at_or_below", Q(0), Q(0))
        elif where == len(positions):
            result[mv] = ("right_censored", None, None)
        else:
            j = positions[where]
            q0, q1 = profile.charge[j - 1:j + 1]
            v0, v1 = profile.volts[j - 1:j + 1]
            charge = q0 + (q1 - q0) * (v0 - cutoff) / (v0 - v1)
            result[mv] = ("crossed", charge, chord.work(charge))
    return result


def aggregate(patterns, mV):
    return {mv: sum(row[mv] == "positive" for row in patterns) for mv in mV}


def common_offset_count(nominal_counts, mV, radius):
    return {mv: min(nominal_counts[x] for x in range(mv - radius, mv + radius + 1)) for mv in mV}


def qualifying_range(counts, minimum, anchor):
    start = anchor if counts.get(anchor, -1) >= minimum else anchor - 1
    if counts.get(start, -1) < minimum:
        return None
    end = start + 1
    while counts.get(start - 1, -1) >= minimum:
        start -= 1
    while counts.get(end, -1) >= minimum:
        end += 1
    return [start, end]
