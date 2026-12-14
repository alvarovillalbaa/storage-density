"""Hermite representation and exact bounding of the warmed free-energy curvature."""

from fractions import Fraction as Q
from functools import lru_cache

from interval import Bound as B, ZERO, ONE, TWO, THREE, SIX


def evaluate(poly, x):
    value = poly[-1]
    for coefficient in reversed(poly[:-1]):
        value = coefficient + x * value
    return value


def derive(poly):
    return [B(i) * v for i, v in enumerate(poly) if i]


def reciprocal(x):
    return ONE / x + ONE / (ONE - x)


def reciprocal_slope(x):
    return ONE / (ONE - x).square() - ONE / x.square()


def reciprocal_second(x):
    return TWO / (x.square() * x) + TWO / ((ONE - x).square() * (ONE - x))


def basis(s, width):
    q = ONE - s
    return (q.square() * (ONE + TWO * s), width * s * q.square(),
            s.square() * (THREE - TWO * s), -width * s.square() * q)


def moments(a, b, x, width):
    span = b - a
    # s varies as center + radius*t on [-1, 1].
    center = ((a + b) / TWO - x) / width
    radius = span / (TWO * width)
    m2 = center.square() + radius.square() / THREE
    m3 = center * (center.square() + radius.square())
    n = radius / THREE
    n2 = TWO * center * n
    n3 = radius * (center.square() + radius.square() / B(5))
    average = (ONE - THREE * m2 + TWO * m3, width * (center - TWO * m2 + m3),
               THREE * m2 - TWO * m3, width * (m3 - m2))
    odd = (TWO * n3 - THREE * n2, width * (n - TWO * n2 + n3),
           THREE * n2 - TWO * n3, width * (n3 - n2))
    integral = tuple(span * v for v in average)
    weighted = tuple(span.square() / TWO * (u + v) for u, v in zip(average, odd, strict=True))
    return integral, weighted


class Family:
    def __init__(self, coefficients, delta, logs):
        self.reference_curvature = [B(Q(i * (i - 1)) * Q(lo), Q(i * (i - 1)) * Q(hi))
                                    for i, (lo, hi) in enumerate(coefficients, 2)]
        self.reference_slope = derive(self.reference_curvature)
        self.reference_second = derive(self.reference_slope)
        self.warm = ONE + B(delta)
        self.logs = logs

    def reference(self, x):
        return reciprocal(x) + evaluate(self.reference_curvature, x)

    @lru_cache(maxsize=16384)
    def logit(self, point):
        return self.logs(point) - self.logs(1 - point)

    @lru_cache(maxsize=16384)
    def remainder(self, a, b):
        return B(a) * (self.logs(a) - self.logs(b)) + B(1 - a) * (self.logs(1 - a) - self.logs(1 - b))

    def on(self, x, y):
        return Hermite(self, x, y)


class Hermite:
    def __init__(self, family, x, y):
        self.family, self.x, self.y = family, x, y
        width = self.width = y - x
        self.base = reciprocal(x), reciprocal_slope(x), reciprocal(y), reciprocal_slope(y)
        hx = self.hx = self.base[0] + evaluate(family.reference_curvature, x)
        hy = self.hy = self.base[2] + evaluate(family.reference_curvature, y)
        dx = self.dx = self.base[1] + evaluate(family.reference_slope, x)
        dy = self.dy = self.base[3] + evaluate(family.reference_slope, y)
        self.pole_a = ONE / (x.square() * y.square())
        self.pole_b = ONE / ((ONE - x).square() * (ONE - y).square())
        self.kx = -TWO * family.warm * width.square() * (self.pole_a / x + self.pole_b / (ONE - x))
        self.ky = -TWO * family.warm * width.square() * (self.pole_a / y + self.pole_b / (ONE - y))
        self.lx = (reciprocal_second(x) + evaluate(family.reference_second, x)
                   + (SIX * hx + B(4) * width * dx) / width.square())
        self.ly = -(SIX * hx + TWO * width * dx) / width.square()
        self.rx = (TWO * width * dy - SIX * hy) / width.square()
        self.ry = (reciprocal_second(y) + evaluate(family.reference_second, y)
                   + (SIX * hy - B(4) * width * dy) / width.square())

    def terms(self, h):
        return h[0] * self.hx + h[1] * self.dx, h[2] * self.hy + h[3] * self.dy

    def gradients(self, h):
        return (h[1] * self.lx, h[1] * self.rx, h[1] * self.kx), (h[3] * self.ly, h[3] * self.ry, h[3] * self.ky)

    def curvature(self, z):
        h = basis((z - self.x) / self.width, self.width)
        a, b = self.terms(h)
        defect = ((z - self.x).square() * (z - self.y).square()
                  * (self.pole_a / z + self.pole_b / (ONE - z)))
        return (a, b, self.family.warm * defect), self.gradients(h)

    def integrated(self, h, ideal_integral):
        left, right = self.terms(h)
        middle = self.family.warm * (ideal_integral - sum_products(h, self.base))
        return left, right, middle

    def tangent(self, a, b):
        _, h = moments(B(a), B(b), self.x, self.width)
        return self.integrated(h, self.family.remainder(a, b))

    def tangent_gradients(self, a, b):
        abox = B(*a)
        h, weighted = moments(abox, B(b), self.x, self.width)
        lo = self.family.logit(a[0]).lo
        hi = self.family.logit(a[1]).hi
        integral = self.family.logit(b) - B.ticks(lo, hi)
        return (*self.gradients(weighted), tuple(-v for v in self.integrated(h, integral)))


def sum_products(left, right):
    total = ZERO
    for a, b in zip(left, right, strict=True):
        total = total + a * b
    return total


def mean_value(center, gradients, deviations):
    return tuple(value + sum_products(column, deviations)
                 for value, column in zip(center, zip(*gradients, strict=True), strict=True))
