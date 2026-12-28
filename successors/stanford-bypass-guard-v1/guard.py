"""Energy and voltage envelopes over independent cell cutoff errors."""

from fractions import Fraction as Q


def first_jump_ceiling(cells, early, late):
    """Largest candidate first-removal voltage before deducting one drop."""
    latest_first = min(late.values())
    candidates = []
    for key, begin in early.items():
        end = min(late[key], latest_first)
        if begin > end:
            continue
        others = [c.profile for k, c in cells.items() if k != key]
        grid = {begin, end} | {q for p in others for q in p.charge if begin < q < end}
        candidates.append(max(sum(p.at(q) for p in others) for q in grid))
    return max(candidates)


def tail_work(cells, arm, after, drop):
    """Work from an already-certified prefix strictly beyond a charge landmark."""
    total = Q(0)
    for segment in arm["segments"]:
        start = max(after, segment["from_Ah"])
        stop = segment["through_Ah"]
        ids = segment["active_cells"]
        if stop > start:
            total += sum(cells[k].work(stop) - cells[k].work(start) for k in ids)
            total -= (len(cells)-len(ids))*drop*(stop-start)
    return total


def envelope(cells, early_fixed, late_fixed, early_bypass, late_bypass, floor, drop, ceiling):
    early_net = early_bypass["net_work_Wh"]
    late_net = late_bypass["net_work_Wh"]
    early_base = early_fixed["net_work_Wh"]
    late_base = late_fixed["net_work_Wh"]
    early_gain, late_gain = early_net-early_base, late_net-late_base
    lower = tail_work(cells, early_bypass, late_fixed["through_Ah"], drop)
    upper = Q(0) if floor >= ceiling else late_net-early_base
    if not (early_net <= late_net and early_base <= late_base and
            0 <= lower <= min(early_gain, late_gain) <= max(early_gain, late_gain) <= upper):
        raise ValueError("ordered gain enclosure with attainable corner witnesses")
    return {
        "paired_gain_Wh": [lower, upper],
        "class": "guaranteed_gain" if lower > 0 else "zero_gain" if upper == 0 else "unresolved",
        "early_corner_gain_Wh": early_gain,
        "late_corner_gain_Wh": late_gain,
        "bypass_work_extrema_Wh": [early_net, late_net],
        "fixed_work_extrema_Wh": [early_base, late_base],
        "first_post_bypass_voltage_ceiling_V": ceiling,
    }
