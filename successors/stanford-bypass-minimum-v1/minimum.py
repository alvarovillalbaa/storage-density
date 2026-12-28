"""Sharp lower work bounds from earliest feasible cutoff trajectories."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import cache
from itertools import groupby, pairwise
from typing import NamedTuple

from headroom import chooser, hit_windows


class FirstCut(NamedTuple):
    charge: Q
    left: Q
    removed: tuple
    future: tuple


def connected(windows):
    joined = []
    for current in windows:
        if joined and current.start <= joined[-1].stop:
            previous = joined[-1]
            joined[-1] = previous._replace(stop=max(previous.stop, current.stop))
        else:
            joined.append(current)
    return joined


def candidates(windows, deadline):
    available = {k: chooser(spans) for k, spans in windows.items()}
    ends = {k: [w.stop for w in spans] for k, spans in windows.items()}
    edges = sorted({Q(0), deadline} | {q for spans in windows.values() for w in spans
                                       for q in (w.start, w.stop) if q <= deadline})

    def choose(left, right):
        probe = (left + right) / 2
        removed = tuple(k for k, can_trip in available.items() if can_trip(probe))
        if removed:
            future = []
            for k in windows.keys() - set(removed):
                span = windows[k][bisect_right(ends[k], probe)]
                if span.start < right:
                    raise ValueError("constant later-cut schedule throughout first-cut stratum")
                future.append((span.start, not span.includes_start, k))
            return FirstCut(right, left, removed, tuple(sorted(future)))

    for a, b in pairwise(edges):
        for result in (choose(a, a), choose(a, b)):
            if result is not None:
                yield result
    yield choose(deadline, deadline)


def bus_calculator(cells, profile_type, lower, late):
    @cache
    def build(active):
        end = min(late[k] for k in active)
        q = tuple(sorted({lower, end} | {x for k in active for x in cells[k].profile.charge if lower < x < end}))
        v = tuple(sum(cells[k].profile.at(x) for k in active) for x in q)
        return profile_type(q, v)

    @cache
    def low_knots(active, threshold):
        profile = build(active)
        return tuple(q for q, v in zip(profile.charge, profile.volts) if v <= threshold)

    def crosses(active, start, end, threshold):
        profile = build(active)
        knots = low_knots(active, threshold)
        index = bisect_right(knots, start)
        through = min(end, knots[index]) if index < len(knots) else end
        if through == start or profile.at(through) > threshold:
            return None
        j = bisect_left(profile.charge, through) - 1
        before = max(start, profile.charge[j])
        v0, v1 = profile.at(before), profile.at(through)
        if v0 == threshold:
            return before
        return before + (through - before) * (v0 - threshold) / (v0 - v1)

    def rising(active, q):
        profile = build(active)
        right = bisect_right(profile.charge, q)
        return profile.volts[right] > profile.at(q)

    return build, crosses, rising


def limiting_work(cells, event, floor, drop, bus):
    profile, crosses, rising = bus
    start = event.charge
    active = tuple(sorted(cells.keys() - set(event.removed)))
    loss = (len(cells) - len(active)) * drop
    amount = Q(0)
    delayed = False
    if not active or profile(active).at(start) <= floor + loss:
        return amount, start, False
    for charge, cuts in groupby(event.future, key=lambda edge: edge[0]):
        trip = crosses(active, start, charge, floor + loss)
        end = charge if trip is None else trip
        amount += sum(cells[k].work(end) - cells[k].work(start) for k in active) - loss * (end - start)
        if trip is not None:
            return amount, trip, delayed
        start = charge
        for opened, group in groupby(cuts, key=lambda edge: edge[1]):
            active = tuple(sorted(set(active) - {k for _, _, k in group}))
            delayed = delayed or opened
            if not active:
                return amount, charge, delayed
            loss = (len(cells) - len(active)) * drop
            margin = profile(active).at(charge) - floor - loss
            if margin < 0 or (margin == 0 and not (opened and rising(active, charge))):
                return amount, charge, delayed
    raise ValueError("exhaustive qualifying cutoff schedule")


def lower_arms(cells, profile_type, late, cutoff, labelled):
    width_max = max(width for width, _, _ in labelled)
    lower = min(hit_windows(c.profile, cutoff, cutoff + 2 * width_max)[0].start for c in cells.values())
    bus = bus_calculator(cells, profile_type, lower, late)
    deadline = min(late.values())

    @cache
    def first_cuts(width):
        windows = {k: connected(hit_windows(c.profile, cutoff, cutoff + 2 * width)) for k, c in cells.items()}
        return list(candidates(windows, deadline))

    result = {}
    for key, label in labelled.items():
        if label != "guaranteed_gain":
            result[key] = {"infimum_Wh": Q(0), "attained": True, "certificate": "headroom_zero"}
            continue
        width, floor, drop = key
        best = None
        for event in first_cuts(width):
            gain, stop, delayed = limiting_work(cells, event, floor, drop, bus)
            attained = event.left == event.charge and not delayed
            if gain == 0 and attained:
                raise ValueError("attained zero contradicts verified positive headroom")
            if best is None or (gain, not attained) < (best["infimum_Wh"], not best["attained"]):
                best = {"infimum_Wh": gain, "attained": attained, "certificate": "earliest_cut_path",
                        "first_Ah": event.charge, "first_span_left_Ah": event.left, "removed": event.removed,
                        "later_cut_limits": event.future, "through_Ah": stop, "influential_open_cut": delayed}
        result[key] = best
    return result
