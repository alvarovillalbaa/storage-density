"""Exact sign certificates from monotone discharge energy bounds."""

from itertools import pairwise


def sign(box):
    if box is None:
        return "unsupported"
    low, high = box
    if low > 0:
        return "positive"
    if high < 0:
        return "negative"
    return "unresolved"


def contrast(windows):
    if None in windows or windows[0][0] <= 0:
        return None
    (r0, r1), (c0, c1), (f0, f1), (a0, a1) = windows
    return f0 * c0 - r1 * a1, f1 * c1 - r0 * a0


def energy_window(role, a, b, choose):
    earliest, latest = role[b], role[a]
    if None in earliest or None in latest:
        return None
    lo, hi = choose(earliest), choose(latest)
    if lo > hi:
        raise ValueError("monotone first-crossing energy required")
    return lo, hi


def independent(roles, a, b, offset):
    pessimistic = (max, min, min, max)
    optimistic = (min, max, max, min)
    bounds = []
    for order, signs in ((pessimistic, (-1, 1, 1, -1)), (optimistic, (1, -1, -1, 1))):
        bounds.append(contrast([energy_window(role, a + direction * offset, b + direction * offset, choose)
                                for role, direction, choose in zip(roles, signs, order, strict=True)]))
    # The reference energy must be positive even at its earliest allowed stop.
    if None in bounds:
        return "unsupported"
    low, high = bounds
    if low[0] > 0:
        return "positive"
    if high[1] < 0:
        return "negative"
    if low[1] < 0 < high[0]:
        return "both_signs"
    return "unresolved"


def shared(nominal, a, b, offset):
    reachable = {nominal[v] for v in range(a - offset, b + offset)}
    if "unsupported" in reachable:
        return "unsupported"
    if reachable in ({"positive"}, {"negative"}):
        return next(iter(reachable))
    common = {nominal[v] for v in range(b - offset, a + offset)}
    if {"positive", "negative"} <= common:
        return "both_signs"
    return "unresolved"


def runs(status_by_mV):
    spans = []
    for mv, after in pairwise(status_by_mV):
        state = status_by_mV[mv]
        if spans and spans[-1][2] == state:
            spans[-1][1] = after
        else:
            spans.append([mv, after, state])
    return spans
