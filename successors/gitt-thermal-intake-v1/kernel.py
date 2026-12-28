"""Exact literal clock statistics; sensor volts never become heat."""
from collections import Counter
from fractions import Fraction as F


def exact(value):
    return F(*value.as_integer_ratio())


def summarize(rows, channels):
    assert rows and len(channels) == 3
    times = [exact(row[0]) for row in rows]
    steps = [b-a for a, b in zip(times, times[1:])]
    positive = [x for x in steps if x > 0]
    return {
        'rows': len(rows), 'numeric_cells': 3*len(rows),
        'time_first_s': str(times[0]), 'time_last_s': str(times[-1]),
        'time_range_s': list(map(str, [min(times), max(times)])),
        'zero_time_steps': sum(x == 0 for x in steps),
        'reverse_time_steps': sum(x < 0 for x in steps),
        'positive_time_steps': len(positive),
        'positive_cadence_range_s': list(map(str, [min(positive), max(positive)])) if positive else None,
        'channels': {name: {'range': [str(exact(min(row[j] for row in rows))),
                                      str(exact(max(row[j] for row in rows)))]}
                     for j, name in enumerate(channels)},
    }


def literal_pair(thermal, electrical):
    t = [exact(row[0]) for row in thermal]
    e = [exact(row[0]) for row in electrical]
    result = {'status': 'LITERAL_SHARED_ORIGIN_HYPOTHESIS_ONLY', 'common_physical_clock_established': False}
    if any(b < a for values in [t, e] for a, b in zip(values, values[1:])):
        return dict(result, status='REFUSED_CLOCK_REVERSAL')
    tc, ec = Counter(t), Counter(e)
    unique = list(tc)
    i = inside = hits = shared = products = brackets = 0
    maximum = None
    for value, count in ec.items():
        if t[0] <= value <= t[-1]:
            inside += count
        while i < len(unique) and unique[i] < value:
            i += 1
        if i < len(unique) and unique[i] == value:
            hits += count
            shared += 1
            products += count*tc[value]
        elif 0 < i < len(unique):
            brackets += count
            width = unique[i]-unique[i-1]
            maximum = width if maximum is None else max(maximum, width)
    return dict(result, electrical_rows_inside_closed_thermal_span=inside,
                electrical_rows_at_thermal_timestamp=hits, unique_shared_timestamps=shared,
                equal_timestamp_row_pairs=products, bracketed_electrical_rows=brackets,
                maximum_bracket_width_s=None if maximum is None else str(maximum))
