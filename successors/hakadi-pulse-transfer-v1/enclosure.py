"""Exact range support and translation search for the pulse-transfer model."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import product

from pulse import CHARGE, TICKS, require


def interp(x, y, q):
    i = bisect_right(x, q) - 1
    require(0 <= i < len(x) and q <= x[-1], "supported interpolation")
    if q == x[i]:
        return Q(y[i])
    return y[i] + Q(q - x[i], x[i + 1] - x[i]) * (y[i + 1] - y[i])


class Range:
    def __init__(self, static, ratio, window):
        x, vi = static
        left = max(0, bisect_left(x, window[0]) - 1)
        right = min(len(x), bisect_right(x, window[1]) + 1)
        self.x = x[left:right]
        self.y = [v * ratio.denominator + i * ratio.numerator for v, i in vi[left:right]]
        self.scale = TICKS * ratio.denominator
        size = len(self.y)
        tree = [None] * size + [(v, v) for v in self.y]
        for i in reversed(range(1, size)):
            lo1, hi1 = tree[2*i]
            lo2, hi2 = tree[2*i + 1]
            tree[i] = min(lo1, lo2), max(hi1, hi2)
        self.tree = tree

    def at(self, q):
        return interp(self.x, self.y, q) / self.scale

    def interval(self, lo, hi):
        a, b = self.at(lo), self.at(hi)
        low, high = min(a, b), max(a, b)
        length = len(self.y)
        i = bisect_right(self.x, lo) + length
        j = bisect_left(self.x, hi) + length
        while i < j:
            if i % 2:
                a, b = self.tree[i]
                low, high = min(low, Q(a, self.scale)), max(high, Q(b, self.scale))
                i += 1
            if j % 2:
                j -= 1
                a, b = self.tree[j]
                low, high = min(low, Q(a, self.scale)), max(high, Q(b, self.scale))
            i //= 2
            j //= 2
        return low, high


def box(radius, dimension, address):
    bounds = [(-radius, radius)] * dimension
    for i, half in enumerate(address):
        coordinate = i % dimension
        lo, hi = bounds[coordinate]
        middle = (lo + hi) / 2
        bounds[coordinate] = (lo, middle) if half == "0" else (middle, hi)
    return bounds


def score(projections, shifts):
    delta1, delta2 = shifts if len(shifts) == 2 else shifts * 2
    delta1 *= CHARGE
    delta2 *= CHARGE
    values = [slow.at(q + delta1) - fast.at(q + delta2) for q, slow, fast in projections]
    low, high = min(values), max(values)
    return {"shifts_Ah": shifts, "bias_V": (low + high)/2, "maximum_residual_V": (high - low)/2,
            "no_bias_residual_V": max(map(abs, values)), "signed_anchor_residuals_V": values}


def lower_bound(projections, domains):
    a, b = domains if len(domains) == 2 else domains * 2
    lower, upper = [], []
    for q, slow, fast in projections:
        s0, s1 = slow.interval(q + a[0]*CHARGE, q + a[1]*CHARGE)
        f0, f1 = fast.interval(q + b[0]*CHARGE, q + b[1]*CHARGE)
        lower.append(s0 - f1)
        upper.append(s1 - f0)
    return max(Q(0), (max(lower) - min(upper))/2)


def brackets(projections, mode, radius, tol, budget):
    dimension = 1 if mode == "shared" else 2
    nominal = score(projections, (Q(0),)*dimension)
    incumbent = nominal
    leaves = {}

    def try_shifts(coordinates):
        nonlocal incumbent
        trial = score(projections, coordinates)
        rank = lambda result: (result["maximum_residual_V"], result["shifts_Ah"])
        if rank(trial) < rank(incumbent):
            incumbent = trial

    for coordinates in product((-radius, radius), repeat=dimension):
        try_shifts(coordinates)

    def visit(address):
        domains = box(radius, dimension, address)
        try_shifts(tuple((a + b)/2 for a, b in domains))
        leaves[address] = lower_bound(projections, domains)

    visit("")
    for _ in range(budget):
        address = min(leaves, key=lambda name: (leaves[name], name))
        if incumbent["maximum_residual_V"] - leaves[address] <= tol:
            break
        del leaves[address]
        visit(address + "0")
        visit(address + "1")
    lower = min(leaves.values())
    upper = incumbent["maximum_residual_V"]
    require(lower <= upper, "continuous lower bound and exact attaining residual")
    return {"minimum_residual_V": [lower, upper], "nominal": nominal, "witness": incumbent,
            "box_cov": leaves, "target_width_met": upper - lower <= tol}
