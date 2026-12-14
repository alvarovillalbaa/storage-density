"""Finite-rest thresholds conditional on a maximum starting-charge span."""

from fractions import Fraction as Q
from itertools import permutations
from math import lcm

from alignment import graph, solve
from threshold import Constraints, bracket


class BoundedOrigins(Constraints):
    def __init__(self, labels, landmarks, rate, span):
        super().__init__(labels, landmarks, rate)
        self.origin_edges = {pair: -span for pair in permutations(range(len(labels)), 2)}
        factor = lcm(self.scale, span.denominator) // self.scale
        self.scale *= factor
        self.constant = {edge: weight * factor for edge, weight in self.constant.items()}
        self.varying = [(edge, gap * factor, intercept * factor) for edge, gap, intercept in self.varying]
        self.current.update(self.origin_edges)
        self.constant.update({edge: int(value * self.scale) for edge, value in self.origin_edges.items()})


def threshold(labels, landmarks, rate, span, plan, reference):
    problem = BoundedOrigins(labels, landmarks, rate, span)
    lo, hi, proof = bracket(problem, Q(plan["initial_feasible_halfwidth_mV"]),
                            plan["bisection_steps"], plan["maximum_cycle_steps"])
    links = graph(labels, landmarks, hi, rate) | problem.origin_edges
    fit = solve(links, problem.n, len(labels))
    if fit["status"] != "feasible":
        raise ValueError("Expected feasible upper fit under the starting-span cap")
    relation = "compatible" if hi <= reference else "excluded" if lo > reference else "unresolved"
    return {"halfwidth_mV": [lo, hi], "lower_certificate": proof, "upper_fit": fit,
            "at_gitt_reference": relation}
