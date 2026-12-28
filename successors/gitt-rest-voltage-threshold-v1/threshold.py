"""Certify an exact threshold or an enclosure by positive-cycle bounds."""

from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import lcm

from alignment import graph, longest, solve


class Constraints:
    def __init__(self, labels, samples, rate):
        self.n = len(labels) + len(samples)
        self.rate = rate
        self.current = {}
        recent = {label: (i, Q(0), Q(0)) for i, label in enumerate(labels)}
        for j, row in enumerate(samples, len(labels)):
            i, lo, hi = recent[row["label_min"]]
            lower, upper = row["integrated_mAh"]
            self.current[i, j], self.current[j, i] = lower - lo, hi - upper
            recent[row["label_min"]] = j, lower, upper
        self.voltage = {}
        for (i, a), (j, b) in combinations(enumerate(samples, len(labels)), 2):
            if a["delay_s"] == b["delay_s"]:
                gap = a["voltage_mV"] - b["voltage_mV"]
                if gap:
                    edge = (i, j) if gap > 0 else (j, i)
                    self.voltage[edge] = abs(gap)
        self.scale = lcm(*(x.denominator for x in self.current.values()),
                         *(g.denominator for g in self.voltage.values()))
        if rate:
            self.scale *= rate.numerator
        self.constant = {edge: int(w * self.scale) for edge, w in self.current.items()}
        self.varying = [(edge, int(g * self.scale), int(g / rate * self.scale) if rate else 0)
                        for edge, g in self.voltage.items()]

    def edges(self, eps):
        cutoff = 2 * eps * self.scale
        drop = cutoff / self.rate if self.rate else Q(0)
        scale = lcm(cutoff.denominator, drop.denominator)
        cutoff, drop = int(cutoff * scale), int(drop * scale)
        links = {edge: w * scale for edge, w in self.constant.items()}
        for edge, gap, intercept in self.varying:
            if gap * scale > cutoff:
                weight = intercept * scale - drop
                links[edge] = max(weight, links.get(edge, weight))
        return [(u, v, weight) for (u, v), weight in links.items()]

    def exclusion(self, eps):
        _, _, cycle = longest(self.edges(eps), self.n)
        if cycle is None:
            return None
        intercept = slope = Q(0)
        roles, breakpoints = [], []
        for edge in pairwise(cycle + cycle[:1]):
            current = self.current.get(edge)
            gap = self.voltage.get(edge, Q(0))
            if gap > 2 * eps:
                weight = (gap - 2 * eps) / self.rate if self.rate else Q(0)
                if current is None or weight >= current:
                    roles.append("voltage")
                    breakpoints.append(gap / 2)
                    if self.rate:
                        intercept += gap / self.rate
                        slope += 2 / self.rate
                    continue
            if current is None:
                raise ValueError("Missing active edge on positive cycle")
            roles.append("current")
            intercept += current
        if not breakpoints or intercept - slope * eps <= 0:
            raise ValueError("Expected positive cycle with a voltage edge")
        disappearance = min(breakpoints)
        zero = intercept / slope if slope else None
        boundary = min(disappearance, zero) if zero is not None else disappearance
        return {"probe_halfwidth_mV": eps, "cycle": cycle, "edge_roles": roles,
                "first_disappearance_mV": disappearance, "zero_cycle_weight_mV": zero,
                "necessary_halfwidth_mV": boundary}


def bracket(problem, hi, bisections, steps):
    if problem.exclusion(hi) is not None:
        raise ValueError("Initial upper endpoint must be feasible")
    lo = Q(0)
    certificate = problem.exclusion(lo)
    if certificate is None:
        return lo, lo, None
    lo = certificate["necessary_halfwidth_mV"]
    for _ in range(bisections):
        if lo == hi:
            break
        probe = (lo + hi) / 2
        result = problem.exclusion(probe)
        if result is None:
            hi = probe
        else:
            certificate = result
            lo = result["necessary_halfwidth_mV"]
    for _ in range(steps):
        if lo == hi:
            break
        result = problem.exclusion(lo)
        if result is None:
            hi = lo
            break
        certificate = result
        lo = result["necessary_halfwidth_mV"]
    if lo > hi:
        raise ValueError("Cycle excludes a known feasible setting")
    return lo, hi, certificate


def measure(labels, samples, rate, plan):
    problem = Constraints(labels, samples, rate)
    lo, hi, certificate = bracket(problem, Q(plan["initial_feasible_halfwidth_mV"]),
                                  plan["bisection_steps"], plan["maximum_cycle_steps"])
    upper_fit = solve(graph(labels, samples, hi, rate), problem.n, len(labels))
    if upper_fit["status"] != "feasible":
        raise ValueError("Threshold upper endpoint must admit a fit")
    return {"halfwidth_mV": [lo, hi], "lower_certificate": certificate, "upper_fit": upper_fit}
