"""One-state thermal updates and an exact passive model exclusion bound."""

from decimal import Decimal, ROUND_HALF_EVEN

NANO = 10 ** 9


def propagate(initial, anchor, ambient, anchor_s, target_s, tau):
    """Forecast in nK after estimating a nonnegative source in nK/s."""
    if not 0 < anchor_s < target_s:
        raise ValueError("anchor must precede the forecast target")

    def factors(seconds):
        if tau is None:
            return Decimal(1), Decimal(seconds)
        x = (-Decimal(seconds) / tau).exp()
        return x, tau * (1 - x)

    x, w = factors(anchor_s)
    source = max(0, (anchor - ambient - x * (initial - ambient)) / w)
    x, w = factors(target_s - anchor_s)
    return int((ambient + x * (anchor - ambient) + w * source).to_integral_value(rounding=ROUND_HALF_EVEN))


def exclusion(initial, anchor, target, n, error):
    """Return the strict direction and minimum guaranteed gap in nK."""
    if n < 2 or error < 0:
        raise ValueError("an integer multiple after the anchor and nonnegative error are required")
    from_persistence = target - anchor
    from_straight_line = target - (n * anchor - (n - 1) * initial)
    lower = min(from_persistence - 2 * error, from_straight_line - 2 * n * error)
    upper = max(from_persistence + 2 * error, from_straight_line + 2 * n * error)
    if lower > 0:
        return "above", lower
    if upper < 0:
        return "below", -upper
    return "inside_or_indeterminate", 0
