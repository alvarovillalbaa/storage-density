"""Exact deadline, prefix guard and terminal work for one discharge trace."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import accumulate
from math import ceil


def interval_work(duration, initial_v, final_v, initial_i, final_i):
    return duration * (2 * initial_v * initial_i + initial_v * final_i +
                       final_v * initial_i + 2 * final_v * final_i) / 21600


class Trace:
    def __init__(self, samples):
        times, voltage, current = zip(*samples)
        if len(times) < 2 or times[0] < 0 or any(a >= b for a, b in zip(times, times[1:])) or min(voltage) <= 0 or min(current) <= 0:
            raise ValueError("ordered discharge samples with positive voltage and current")
        self.time = tuple(t - times[0] for t in times)
        self.voltage, self.current = voltage, current
        self.negative_minimum = tuple(accumulate((-v for v in voltage), max))
        self.energy = tuple(accumulate(
            (interval_work(b - a, v, w, i, j) for a, b, v, w, i, j in
             zip(self.time, self.time[1:], voltage, voltage[1:], current, current[1:])), initial=Q(0)))

    def first(self, level):
        j = bisect_left(self.negative_minimum, -level)
        if j == 0:
            return self.time[0]
        if j == len(self.time):
            return None
        before, after = self.voltage[j - 1:j + 1]
        return self.time[j - 1] + (self.time[j] - self.time[j - 1]) * (before - level) / (before - after)

    def bracket(self, time):
        if not self.time[0] <= time <= self.time[-1]:
            raise ValueError("time outside the trace")
        i = bisect_right(self.time, time) - 1
        v, current = self.voltage[i], self.current[i]
        if time == self.time[i]:
            return i, v, current
        part = (time - self.time[i]) / (self.time[i + 1] - self.time[i])
        return i, v + part * (self.voltage[i + 1] - v), current + part * (self.current[i + 1] - current)

    def prefix_minimum(self, time):
        i, v, _ = self.bracket(time)
        return min(v, -self.negative_minimum[i])

    def work(self, time):
        i, v, current = self.bracket(time)
        return self.energy[i] + interval_work(time - self.time[i], self.voltage[i], v, self.current[i], current)

    def guard(self, touch, delay, bias, scale):
        deadline = touch - delay
        return ceil(scale * (self.prefix_minimum(deadline) + bias)) if deadline >= 0 else None

    def endpoints(self, code, delay, bias, scale):
        threshold = Q(code, scale)
        return tuple(None if (trigger := self.first(threshold - error)) is None else trigger + delay
                     for error in (-bias, bias))
