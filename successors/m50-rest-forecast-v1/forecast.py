"""Calibrate recovery shapes and predict zero-current terminal voltage."""

from decimal import Decimal
from fractions import Fraction
from statistics import mean
from typing import NamedTuple


class Point(NamedTuple):
    time: Fraction
    voltage: Fraction
    cell_temperature: Fraction
    chamber_temperature: Fraction


def decimal(value):
    return Decimal(value.numerator) / Decimal(value.denominator)


def kernel(family, tau, time):
    t = decimal(time)
    if family == 'exponential':
        return -(-t / tau).exp()
    if family == 'inverse_root':
        return -1 / (t + tau).sqrt()
    raise ValueError(f'Unknown relaxation family {family}')


def fit(prefix, family, tau):
    last = prefix[-1]
    anchor = kernel(family, tau, last.time)
    changes = [kernel(family, tau, p.time) - anchor for p in prefix[:-1]]
    observed = [decimal(p.voltage - last.voltage) for p in prefix[:-1]]
    numerator = sum(x * y for x, y in zip(changes, observed, strict=True))
    amplitude = max(Decimal(0), numerator / sum(x * x for x in changes))
    squared_error = sum((observed_y - amplitude * x) ** 2
                        for x, observed_y in zip(changes, observed, strict=True))
    return amplitude, squared_error


def estimate(prefix, family, tau, horizons):
    amplitude, sse = fit(prefix, family, tau)
    anchor = prefix[-1]
    h0 = kernel(family, tau, anchor.time)
    forecasts = tuple(decimal(anchor.voltage) + amplitude * (kernel(family, tau, t) - h0)
                      for t in horizons)
    return forecasts, sse


def select_donor_scales(donors, t_grid, horizons):
    scales = {}
    for family in ('exponential', 'inverse_root'):
        def loss(tau):
            return sum(
                abs(p - decimal(y.voltage))
                for donor in donors
                for p, y in zip(estimate(donor['prefix'], family, tau, horizons)[0],
                                donor['reference'], strict=True)
            )
        scales[family] = min(t_grid, key=lambda tau: (loss(tau), tau))
    return scales


def predictions(prefix, current, donors, scales, t_grid, horizons):
    observed = decimal(prefix[-1].voltage)
    results = {'persistence': (None, (observed,) * len(horizons))}
    same_current = [donor for donor in donors if donor['current_A'] == current]
    for name, selection in (('pooled_donor', donors), ('same_current_donor', same_current)):
        means = tuple(mean(decimal(d['reference'][i].voltage - d['prefix'][-1].voltage)
                           for d in selection) for i in range(len(horizons)))
        results[name] = None, tuple(observed + change for change in means)
    for family, scale in scales.items():
        local = min(t_grid, key=lambda tau: (fit(prefix, family, tau)[1], tau))
        for label, tau in (('prefix', local), ('donor_tau', scale)):
            results[family + '_' + label] = tau, estimate(prefix, family, tau, horizons)[0]
    return results
