"""Reconstruct voltage episodes and evaluate persistence in shared charge."""

from fractions import Fraction as Q
from itertools import pairwise


def episodes(curve, level, strict, scale):
    """Sublevel components, or closures of strict components in the left limit."""
    threshold = level * scale

    def inside(v):
        return v < threshold if strict else v <= threshold

    def edge(i, left, right):
        t0, v0, _ = left
        t1, v1, _ = right
        f = (threshold-v0)/(v1-v0)
        q, _ = curve.partial(i, f)
        return q, (t0-curve.points[0][0]+f*(t1-t0))/scale

    start = (Q(0), Q(0)) if inside(curve.points[0][1]) else None
    for i, (left,right) in enumerate(pairwise(curve.points)):
        if inside(left[1]) == inside(right[1]):
            continue
        contact = edge(i,left,right)
        if start is None:
            start = contact
        else:
            yield start,contact
            start = None
    if start is not None:
        yield start, (curve.prefix_at(len(curve.points)-1)[0], Q(curve.points[-1][0]-curve.points[0][0],scale))


def records(components, cap):
    previous = Q(-1)
    for start,end in components:
        width = end[0]-start[0]
        if width <= previous:
            continue
        yield {"start_Ah": start[0], "end_Ah": end[0],
               "elapsed_start_s": start[1], "elapsed_end_s": end[1]}
        previous = width
        if width > cap:
            return


def width(row):
    return row["end_Ah"]-row["start_Ah"]


def anchors(histories, charge, inclusive):
    selected = []
    for history in histories:
        qualifying = (w for w in history if width(w)>charge or (inclusive and width(w)==charge))
        selected.append(next(qualifying)["start_Ah"])
    return selected


def terminal_work(starts, increment, shift, prefix):
    stops = [s+increment for s in starts]
    limits = []
    for advances in ((shift,Q(0)),(Q(0),shift)):
        common = min(q-a for q,a in zip(stops,advances))
        lo = hi = Q(0)
        for a,w in zip(advances,prefix):
            alo,ahi = w(a)
            blo,bhi = w(a+common)
            lo += blo-ahi
            hi += bhi-alo
        limits.append((lo,hi))
    return tuple(map(min,zip(*limits)))
