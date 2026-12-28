"""Fit a passive, constant-source surface-temperature response."""

from bisect import bisect_left
from decimal import Decimal as D
from typing import NamedTuple


class Trace(NamedTuple):
    time: tuple
    temperature: tuple
    first_current: D

    def at(self, t):
        if not self.time[0] <= t <= self.time[-1]:
            raise ValueError("temperature time lies outside the trace")
        j = bisect_left(self.time, t)
        if self.time[j] == t:
            return self.temperature[j]
        lo, hi = self.time[j - 1], self.time[j]
        a, b = self.temperature[j - 1], self.temperature[j]
        return a + (b - a) * (t - lo) / (hi - lo)


def factors(t, tau):
    if tau is None:
        return D(1), D(t)
    retention = (-D(t) / tau).exp()
    return retention, (1 - retention) * tau


def estimate(initial, ambient, elapsed, tau, rate):
    retention, heating = factors(elapsed, tau)
    return ambient + (initial - ambient) * retention + rate * heating


def fit(trace, ambient, spacing_s, grid):
    samples = [(t, trace.at(t)) for t in range(spacing_s, int(trace.time[-1]) + 1, spacing_s)]
    if not samples:
        raise ValueError("calibration times lie in the observed discharge")
    candidates = []
    for tau in grid:
        terms = []
        for t, observed in samples:
            retention, heating = factors(t, tau)
            target = observed - ambient - (trace.temperature[0] - ambient) * retention
            terms.append((heating, target))
        rate = max(D(0), sum(x * y for x, y in terms) / sum(x * x for x, _ in terms))
        sse = sum((y - rate * x) ** 2 for x, y in terms)
        candidates.append((sse, tau, rate))
    value, tau, rate = min(candidates, key=lambda trial: trial[0])
    return {"tau_s": tau, "source_K_per_s": rate, "calibration_sse_K2": value,
            "calibration_targets": len(samples)}
