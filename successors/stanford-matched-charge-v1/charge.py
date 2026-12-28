"""Exact cutoff and certified charge-domain electrical integrals."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from typing import NamedTuple

SCALE = 10**24
CHARGE_DENOMINATOR = 7200 * SCALE**2
ENERGY_DENOMINATOR = 21600 * SCALE**3


def require(ok, message):
    if not ok:
        raise ValueError(message)


def band_difference(a, b):
    return a[0] - b[1], a[1] - b[0]


class Trace(NamedTuple):
    points: tuple
    charge: list
    energy: list
    levels: tuple
    first_stops: tuple

    def endpoint(self, cutoff):
        k = bisect_right(self.levels, cutoff) - 1
        return None if k < 0 else self.first_stops[k]

    def prefix_at(self, index):
        return Q(self.charge[index], CHARGE_DENOMINATOR), Q(self.energy[index], ENERGY_DENOMINATOR)

    def partial(self, index, x):
        t0, v0, i0 = self.points[index]
        t1, v1, i1 = self.points[index + 1]
        dt = (t1 - t0) * x
        v = v0 + x * (v1 - v0)
        i = i0 + x * (i1 - i0)
        q = self.charge[index] + dt * (i0 + i)
        e = self.energy[index] + dt * (2 * v0 * i0 + v0 * i + v * i0 + 2 * v * i)
        return q / CHARGE_DENOMINATOR, e / ENERGY_DENOMINATOR

    def stop(self, cutoff):
        j = self.endpoint(cutoff)
        if j is None:
            return None
        if j == 0:
            return Q(0), Q(0)
        a, b = self.points[j - 1][1], self.points[j][1]
        return self.partial(j - 1, Q(a - cutoff) / (a - b))

    def stop_bounds(self, cutoff, radius):
        first = self.endpoint(cutoff + radius)
        last = self.endpoint(cutoff - radius)
        if first is None or last is None:
            return None
        early = self.prefix_at(max(0, first - 1))
        late = self.prefix_at(last)
        return (early[0], late[0]), (early[1], late[1])

    def at_charge(self, target_Ah, bits):
        target = target_Ah * CHARGE_DENOMINATOR
        j = bisect_left(self.charge, target)
        require(0 <= target <= self.charge[-1], 'target charge on admitted trace')
        if self.charge[j] == target:
            exact = self.prefix_at(j)[1]
            return exact, exact
        i = j - 1
        t0, _, i0 = self.points[i]
        t1, _, i1 = self.points[j]
        h = t1 - t0
        target -= self.charge[i]
        low, high = 0, 1 << bits
        scale = high
        rhs = target.numerator * scale * scale
        slope = 2 * i0 * scale
        while high - low > 1:
            mid = (high + low) // 2
            lhs = target.denominator * h * mid * (slope + (i1 - i0) * mid)
            if lhs == rhs:
                equal = self.partial(i, Q(mid, scale))[1]
                return equal, equal
            if lhs < rhs:
                low = mid
            else:
                high = mid
        q0, e0 = self.partial(i, Q(low, scale))
        q1, e1 = self.partial(i, Q(high, scale))
        require(q0 < target_Ah <= q1, 'independently evaluated charge inversion bracket')
        return e0, e1

    def local_voltage_range(self, a, b):
        begin = max(0, bisect_right(self.charge, a * CHARGE_DENOMINATOR) - 1)
        end = bisect_left(self.charge, b * CHARGE_DENOMINATOR)
        volts = [v for _, v, _ in self.points[begin:end + 1]]
        return Q(min(volts), SCALE), Q(max(volts), SCALE)


def reconstruct(points):
    require(len(points) > 1 and min(v for _, v, _ in points) > 0
            and min(i for _, _, i in points) > 0, 'positive terminal voltage and current')
    levels, stops = [points[0][1]], [0]
    charge, energy = [0], [0]
    for k, (left, right) in enumerate(pairwise(points), 1):
        t0, v0, i0 = left
        t1, v1, i1 = right
        h = t1 - t0
        require(h > 0, 'increasing discharge clock')
        charge.append(charge[-1] + h * (i0 + i1))
        energy.append(energy[-1] + h * (v0 * i0 + (v0 + v1) * (i0 + i1) + v1 * i1))
        if v1 < levels[-1]:
            levels.append(v1)
            stops.append(k)
    return Trace(tuple(points), charge, energy, tuple(reversed(levels)), tuple(reversed(stops)))


def decompose(reference, stressed, charge_ref, charge_stress, energy_ref, energy_stress, bits):
    low = min(charge_ref[0], charge_stress[0])
    high = min(charge_ref[1], charge_stress[1])
    total = band_difference(energy_ref, energy_stress)
    voltage = band_difference(reference.at_charge(low, bits), stressed.at_charge(low, bits))
    if high > low:
        slopes = band_difference(reference.local_voltage_range(low, high),
                                 stressed.local_voltage_range(low, high))
        voltage = (voltage[0] + min(0, (high - low) * slopes[0]),
                   voltage[1] + max(0, (high - low) * slopes[1]))
    tail = band_difference(total, voltage)
    if charge_ref[0] >= charge_stress[1]:
        tail = max(Q(0), tail[0]), tail[1]
    if charge_stress[0] >= charge_ref[1]:
        tail = tail[0], min(Q(0), tail[1])
    require(tail[0] <= tail[1], 'signed reachable-charge enclosure')
    return {'common_charge_Ah': (low, high), 'energy_loss_Wh': total,
            'voltage_contribution_Wh': voltage, 'charge_reach_contribution_Wh': tail,
            'loss_certified': total[0] > 0, 'charge_dominance_certified': total[0] > 0 and tail[0] > voltage[1]}
