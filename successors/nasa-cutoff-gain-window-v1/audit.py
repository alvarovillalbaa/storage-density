"""Enumerate first-attained drop levels and score every gain partition."""

from fractions import Fraction as Q

from windows import Window


def observed_crossing(times, values, threshold):
    if values[0] <= threshold:
        return times[0]
    for a, b, left, right in zip(values, values[1:], times, times[1:]):
        if a > threshold >= b:
            return (left * (threshold-b) + right * (a-threshold)) / (a-b)
    return None


def sweep_levels(t, v, cutoff, start, end):
    anchor = v[0]
    need = anchor-cutoff
    best_voltage = anchor
    active = []
    for a, b, left, right in zip(v, v[1:], t, t[1:]):
        if left > end:
            break
        if b >= best_voltage:
            continue
        old_drop = anchor-best_voltage
        best_voltage = b
        lo, hi = max(left, start), min(right, end)
        if lo > hi:
            continue
        slope = (a-b)/(right-left)
        bottom = (anchor-a)+slope*(lo-left)
        top = (anchor-b)-slope*(right-hi)
        if top > old_drop:
            weakest = max(old_drop, bottom)
            active.append((need/top, need/weakest if weakest else None, bottom > old_drop))
    if not active:
        return None
    begin, end, end_is_closed = active[-1][0], active[0][1], active[0][2]
    if any(new[1] != prev[0] or new[2] for prev, new in zip(active, active[1:])):
        raise ValueError('first-attainment intervals must join')
    return Window(begin, end, end_is_closed)


def membership(window, gain):
    return not (gain < window.low or
                (window.high is not None and
                 (gain > window.high or (gain == window.high and not window.high_closed))))


def enumerate_gains(windows, caps):
    limit = min(caps, default=None)
    events = {Q(0)}
    for low, high, _ in windows:
        events.update(x for x in (low, high) if x is not None and (limit is None or x < limit))
    if limit is not None:
        events.add(limit)
    ordered = sorted(events)
    candidates = [(x, False, 0) for x in ordered if x != limit]
    candidates += [((a+b)/2, False, b-a) for a, b in zip(ordered, ordered[1:])]
    if limit is None:
        candidates.append((ordered[-1]+1, True, 0))
    hits, _, _, neg_gain = max(
        (sum(membership(w, gain) for w in windows), unbounded, width, -gain)
        for gain, unbounded, width in candidates)
    return -neg_gain, hits
