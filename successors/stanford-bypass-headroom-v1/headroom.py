"""Exact first-passage timing and continuous guarded-bias headroom."""

from bisect import bisect_right
from fractions import Fraction as Q
from functools import cache
from typing import NamedTuple


class Window(NamedTuple):
    start: Q
    stop: Q
    includes_start: bool


def hit_windows(profile, low, high):
    """All first-hit charges as possibly left-open intervals or singletons."""
    minimum = profile.volts[0]
    windows = [Window(Q(0),Q(0),True)] if minimum <= high else []
    for a,b,x,y in profile.intervals():
        if minimum <= low:
            break
        if y < minimum:
            bottom, top = max(low,y), min(high,minimum)
            closed = top < minimum
            if bottom < top or (bottom == top and closed):
                earliest = a+(b-a)*(x-top)/(x-y)
                latest = a+(b-a)*(x-bottom)/(x-y)
                windows.append(Window(earliest,latest,closed))
            minimum = y
    if not windows:
        raise ValueError("Latest cutoff must be observed")
    return windows


def chooser(windows):
    starts = [w.start for w in windows]

    def eligible(q):
        i = bisect_right(starts,q)-1
        # A shared chord endpoint can belong to the preceding interval.
        for j in (i,i-1):
            if j >= 0:
                a,b,closed = windows[j]
                if (a < q or (a == q and closed)) and q <= b:
                    return True
        return False

    return eligible


class Extrema:
    def __init__(self):
        self.minimum = None
        self.event = None
        self.maximum = None

    def update(self, minimum, event, maximum):
        if self.minimum is None or minimum < self.minimum:
            self.minimum = minimum
            self.event = event
        elif minimum == self.minimum and self.event is None:
            self.event = event
        self.maximum = maximum if self.maximum is None else max(self.maximum,maximum)

    def as_dict(self):
        if self.minimum is None:
            raise ValueError("At least one feasible first bypass required")
        return {"infimum_V":self.minimum,"infimum_attained":self.event is not None,
                "minimum_event":self.event,"supremum_V":self.maximum}


def classify(infimum, attained, supremum, floor):
    if floor < infimum or (floor == infimum and not attained):
        return "guaranteed_gain"
    return "zero_gain" if floor >= supremum else "bias_sensitive"


def voltage_model(profiles):
    @cache
    def at(q):
        values = {k:p.at(q) for k,p in profiles.items()}
        return values, sum(values.values())
    return at


def study(profiles, low, high, earliest, latest, drops, at):
    deadline = min(latest.values())
    windows = {k:hit_windows(p,low,high) for k,p in profiles.items()}
    if any(w[0].start != earliest[k] or w[-1].stop != latest[k] for k,w in windows.items()):
        raise ValueError("Same first passages as guarded parent")
    eligibility = {k:chooser(w) for k,w in windows.items()}
    grid = {deadline}
    grid.update(q for p in profiles.values() for q in p.charge if q < deadline)
    grid.update(q for w in windows.values() for span in w for q in span[:2] if q <= deadline)
    grid = sorted(grid)
    extrema = {d:Extrema() for d in drops}
    cap = at(grid[0])[1]
    point_count = span_count = 0

    for i,q in enumerate(grid):
        voltages,total = at(q)
        cap = min(cap,total)
        optional = [k for k,allowed in eligibility.items() if allowed(q)]
        forced = [k for k,t in latest.items() if t == q]
        if optional:
            if not set(forced) <= set(optional):
                raise ValueError("All latest-deadline cells must be eligible")
            point_count += 1
            event = {"first_charge_Ah":q,"removed":optional}
            for drop in drops:
                losses = {k:voltages[k]+drop for k in optional}
                worst = total-sum(losses.values())
                best = total-(sum(losses[k] for k in forced) if forced else min(losses.values()))
                extrema[drop].update(min(cap,worst),event,min(cap,best))
        if i == len(grid)-1:
            break
        right = grid[i+1]
        optional = [k for k,allowed in eligibility.items() if allowed((q+right)/2)]
        if not optional:
            continue
        span_count += 1
        end_volts,end_total = at(right)
        middle_event = {"first_charge_Ah":(q+right)/2,"removed":optional}
        for drop in drops:
            lower_left = min(cap,total-sum(voltages[k]+drop for k in optional))
            lower_right = min(cap,end_total-sum(end_volts[k]+drop for k in optional))
            max_left = total-min(voltages[k]+drop for k in optional)
            max_right = end_total-min(end_volts[k]+drop for k in optional)
            extrema[drop].update(min(lower_left,lower_right),middle_event if lower_left == lower_right else None,
                                 min(cap,max(max_left,max_right)))
    return {d:e.as_dict() for d,e in extrema.items()}, point_count, span_count
