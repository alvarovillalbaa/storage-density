"""Exact supremum of paired bypass work conditional on the first removal."""

from fractions import Fraction as Q
from typing import NamedTuple

from bypass import service, stages
from headroom import hit_windows


class Run(NamedTuple):
    start: Q
    stop: Q
    includes_start: bool


def positive_runs(profile, threshold):
    """Return runs strictly above threshold, including any positive start."""
    begin = None
    for a, b, x, y in profile.intervals():
        if x <= threshold and y <= threshold:
            continue
        if begin is None:
            begin = a if x >= threshold else a + (b - a) * (threshold - x) / (y - x)
            closed = x > threshold
        if y <= threshold:
            end = a + (b - a) * (x - threshold) / (x - y)
            yield Run(begin, end, closed)
            begin = None
    if begin is not None:
        yield Run(begin, profile.charge[-1], closed)


def intersection(run, window, horizon):
    """Earliest point of the overlap, and one attainable interior point if open."""
    first = max(run.start, window.start)
    last = min(run.stop, window.stop, horizon)
    if first > last or first >= min(run.stop, horizon):
        return None
    included = ((first > run.start or run.includes_start) and
                (first > window.start or window.includes_start))
    if included:
        return first, first
    if first < last:
        return first, (first + last) / 2
    return None


def tail_work(cells, active, a, b, drop):
    return sum(cells[k].work(b) - cells[k].work(a) for k in active) - (len(cells) - len(active)) * drop * (b - a)


def continuation(cells, shape, floor, drop):
    pieces, status, end = shape
    ids, profile = pieces[0]
    threshold = floor + (len(cells) - len(ids)) * drop
    later = service(cells, (pieces[1:], status, end), floor, drop)
    for run in positive_runs(profile, threshold):
        carries = run.stop == profile.charge[-1] and profile.volts[-1] > threshold
        yield ids, run, later["net_work_Wh"] if carries else Q(0), later["through_Ah"] if carries else run.stop


def candidate_best(cells, options, drop, horizon, current):
    for first_cell, runs, windows in options:
        for active, run, following, stop in runs:
            if run.start >= horizon:
                break
            for window in windows:
                if window.start >= min(horizon, run.stop):
                    break
                hit = intersection(run, window, horizon)
                if hit is None:
                    continue
                first, probe = hit
                amount = tail_work(cells, active, first, run.stop, drop) + following
                if (amount, probe == first) > (current["supremum_Wh"], current["attained"]):
                    current = {"supremum_Wh": amount, "attained": probe == first, "first_Ah": first,
                               "removed": [first_cell], "through_Ah": stop, "witness_Ah": probe,
                               "witness_gain_Wh": tail_work(cells, active, probe, run.stop, drop) + following}
                break
    return current


def maxima(cells, profile_type, late, widths, floors, drops, cutoff):
    deadline = min(late.values())
    forced = [key for key, q in late.items() if q == deadline]
    fixed = stages(cells, late, profile_type, False)
    all_late = stages(cells, late, profile_type, True)
    singleton = {key: stages(cells, late | {key: Q(0)}, profile_type, True)
                 for key in cells} if deadline else {}
    windows = {e: {key: hit_windows(c.profile, cutoff, cutoff + 2 * e) for key, c in cells.items()}
               for e in widths}
    result = {e: {} for e in widths}
    for floor in floors:
        base = service(cells, fixed, floor, Q(0))
        horizon = min(base["through_Ah"], deadline)
        for drop in drops:
            at_deadline = service(cells, all_late, floor, drop)
            gain = at_deadline["net_work_Wh"] - base["net_work_Wh"]
            runs = {k: list(continuation(cells, s, floor, drop)) for k, s in singleton.items()}
            initial = {"supremum_Wh": gain, "attained": True, "first_Ah": deadline, "removed": forced,
                       "through_Ah": at_deadline["through_Ah"], "witness_Ah": deadline, "witness_gain_Wh": gain}
            for width in widths:
                options = [(k, runs[k], windows[width][k]) for k in singleton]
                result[width][floor, drop] = candidate_best(cells, options, drop, horizon, initial)
    return result
