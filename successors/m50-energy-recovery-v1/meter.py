"""Integrate linear terminal readings and audit the charge and energy ledgers."""

from fractions import Fraction as Q


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integrate(samples, clock, max_gap):
    total_ah = total_wh = Q(0)
    largest_gap = Q(0)
    require(len(samples) > 1, "two or more active samples required")
    for a, b in zip(samples, samples[1:]):
        t = getattr(b, clock) - getattr(a, clock)
        require(0 < t <= max_gap, "positive bounded active interval")
        i, j, v, w = a.current, b.current, a.volts, b.volts
        charge = (i + j) * t / 7200
        work = (2 * i * v + i * w + j * v + 2 * j * w) * t / 21600
        midpoint_current = i + (j - i) / 2
        midpoint_voltage = v + (w - v) / 2
        simpson = (i * v + 4 * midpoint_current * midpoint_voltage + j * w) * t / 21600
        require(work == simpson and charge == midpoint_current * t / 3600, "exact per-interval quadrature parity")
        total_ah += charge
        total_wh += work
        largest_gap = max(largest_gap, t)
    return {"Ah": total_ah, "Wh": total_wh, "intervals": len(samples) - 1, "largest_gap_s": largest_gap}


def recovery(discharge, charge):
    coulomb = discharge["Ah"] / charge["Ah"]
    dis_v, chg_v = (stage["Wh"] / stage["Ah"] for stage in (discharge, charge))
    ratio = discharge["Wh"] / charge["Wh"]
    require(ratio == coulomb * dis_v / chg_v, "multiplicative voltage/charge identity")
    return {"ratio": ratio, "coulomb_ratio": coulomb, "discharge_weighted_V": dis_v, "charge_weighted_V": chg_v,
            "voltage_ratio": dis_v / chg_v, "accepted_minus_recovered_Wh": charge["Wh"] - discharge["Wh"],
            "returned_minus_discharged_Ah": charge["Ah"] - discharge["Ah"]}
