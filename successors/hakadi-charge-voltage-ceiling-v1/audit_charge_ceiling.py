"""Rebuild voltage clipping and rolling-power cubics from the literal source."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import pairwise

from audit_charge_power import source_phase
from run_charge_ceiling import Envelope, POWER_TICKS, comparison, emit, need


class Quadrature:
    def __init__(self, points, window, max_gap):
        self.times, self.volts, self.amps = zip(*points, strict=True)
        self.window = window
        self.prefix = [0]
        for (t, u), (a, b), (c, d) in zip(pairwise(self.times), pairwise(self.volts), pairwise(self.amps), strict=True):
            need(0 < u-t <= max_gap, "covered native sampling interval")
            self.prefix.append(self.prefix[-1] + (u-t)*(a*c + (a+b)*(c+d) + b*d))

    def area6(self, t):
        j = bisect_right(self.times, t) - 1
        h = t - self.times[j]
        if not h:
            return self.prefix[j]
        q = Q(h, self.times[j+1]-self.times[j])
        a, c = self.volts[j], self.amps[j]
        b, d = (1-q)*a + q*self.volts[j+1], (1-q)*c + q*self.amps[j+1]
        return self.prefix[j] + h * (a*c + (a+b)*(c+d) + b*d)

    def mean(self, at):
        return Q(self.area6(at+self.window)-self.area6(at), 6*self.window*POWER_TICKS)

    def mark(self, at):
        return self.mean(at), None

    def bound(self, a, b, left, right):
        f0, f3 = left[0], right[0]
        h = Q(b-a, 3)
        f1, f2 = self.mean(a+h), self.mean(b-h)
        # Solve the two intermediate Bézier equations at 1/3 and 2/3.
        c1 = (18*f1 - 9*f2 - 5*f0 + 2*f3) / 6
        c2 = (18*f2 - 9*f1 - 5*f3 + 2*f0) / 6
        return max(f0, f3, c1, c2)


def literal_starts(points, voltage, window):
    head = points[0][0] if points[0][1] <= voltage else None
    result = []
    for (a, v, _), (b, w, _) in pairwise(points):
        old, new = v <= voltage, w <= voltage
        if old == new:
            continue
        at = Q(a*(w-voltage) + b*(voltage-v), w-v)
        if new:
            head = at
        else:
            need(head is not None, "every eligible region has a beginning")
            if at - head >= window:
                result.append((head, at-window))
            head = None
    if head is not None and points[-1][0] - head >= window:
        result.append((head, points[-1][0]-window))
    return result


def literal_max_voltage(points, start, end):
    times, volts, _ = zip(*points, strict=True)

    def interpolated(t):
        k = bisect_right(times, t) - 1
        if times[k] == t:
            return volts[k]
        return volts[k] + Q(t-times[k], times[k+1]-times[k]) * (volts[k+1]-volts[k])

    return max(interpolated(start), interpolated(end),
               max(volts[bisect_right(times, start):bisect_right(times, end)], default=0))


def audit(plan, recharge_plan, entries, dispatch, before, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()), "same voltage-conditioned first capture")
    old = {r["file"]: r for r in before["recharges"]}
    traces = []
    samples = 0
    for entry in entries:
        records = source_phase(entry, recharge_plan["selection"])
        points = [(t, v, i) for _, t, v, i in records]
        card = old[entry["name"]]
        need(len(points) == card["samples"] and [records[0][0], records[-1][0]] == card["csv_rows_inclusive"]
             and records[-1][0] - records[0][0] + 1 == len(records), "same complete literal recharge phase")
        series = Quadrature(points, recharge_plan["window_ms"], recharge_plan["maximum_observed_gap_ms"])
        traces.append((points, Envelope(series, plan["block_size"])))
        samples += len(points)
    expected = comparison(plan, entries, dispatch, before, traces, marker, literal_starts)
    need(emit(expected) == emit(saved), "literal cubic analysis reproduces all voltage and inverse bounds")
    checked = 0
    for cap, card in saved["curves"].items():
        for (points, envelope), row in zip(traces, card["traces"], strict=True):
            if row["attaining_window_start_ms"] is not None:
                start = Q(row["attaining_window_start_ms"])
                end = start + recharge_plan["window_ms"]
                need(literal_max_voltage(points, start, end) <= int(cap)
                     and envelope.model.mean(start) == Q(row["power_enclosure_W"][0]), "literal attaining eligible window")
                checked += 1
    return {"status": "PASS", "original_git_blobs_checked": len(traces), "charge_samples_checked": samples,
            "rolling_cubic_pieces_checked": sum(saved["rolling_cubic_pieces"]), "voltage_settings_checked": len(saved["curves"]),
            "attaining_windows_checked": checked}
