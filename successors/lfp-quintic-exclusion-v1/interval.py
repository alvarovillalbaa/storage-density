"""Outward fixed-point intervals, with exact integer operations."""

from fractions import Fraction


SCALE = 1 << 72


class Bound:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        hi = lo if hi is None else hi
        self.lo = (lo * SCALE).__floor__()
        self.hi = (hi * SCALE).__ceil__()
        if self.lo > self.hi:
            raise ValueError("interval endpoints out of order")

    @classmethod
    def ticks(cls, lo, hi):
        value = object.__new__(cls)
        value.lo, value.hi = lo, hi
        return value

    def __add__(self, other):
        return self.ticks(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other):
        return self.ticks(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self, other):
        products = (self.lo * other.lo, self.lo * other.hi, self.hi * other.lo, self.hi * other.hi)
        return self.ticks(min(products) // SCALE, -(-max(products) // SCALE))

    def __truediv__(self, other):
        if other.lo <= 0 <= other.hi:
            raise ValueError("interval division across zero")
        pairs = [(value * SCALE, denominator)
                 for value in (self.lo, self.hi) for denominator in (other.lo, other.hi)]
        return self.ticks(min(a // b for a, b in pairs), max(-(-a // b) for a, b in pairs))

    def __neg__(self):
        return self.ticks(-self.hi, -self.lo)

    def square(self):
        lo = 0 if self.lo <= 0 <= self.hi else min(self.lo ** 2, self.hi ** 2)
        hi = max(self.lo ** 2, self.hi ** 2)
        return self.ticks(lo // SCALE, -(-hi // SCALE))

    def intersect(self, other):
        lo, hi = max(self.lo, other.lo), min(self.hi, other.hi)
        if lo > hi:
            raise ValueError("inconsistent interval enclosures")
        return self.ticks(lo, hi)

    def bounds(self):
        return Fraction(self.lo, SCALE), Fraction(self.hi, SCALE)


ZERO, ONE, TWO, THREE, SIX = map(Bound, (0, 1, 2, 3, 6))
