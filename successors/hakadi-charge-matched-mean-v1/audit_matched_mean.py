"""Reconstruct equal-charge windows from literal counts and independent polynomials."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from math import ceil, floor

from audit_charge_ceiling import Quadrature, literal_starts
from audit_charge_power import source_phase
from run_matched_mean import I_SCALE, MICRO, Trace, emit, need, results


class LiteralMeans:
    def __init__(self, points, window, max_gap):
        self.power = Quadrature(points, window, max_gap)
        self.window = window
        self.times = self.power.times
        self.amps = self.power.amps
        self.prefix = [0]
        for (t, u), (a, b) in zip(pairwise(self.times), pairwise(self.amps), strict=True):
            self.prefix.append(self.prefix[-1] + (u-t)*(a+b))

    def charge2(self, t):
        j = bisect_right(self.times, t)-1
        length = t-self.times[j]
        if not length:
            return self.prefix[j]
        a = self.amps[j]
        share = Q(length, self.times[j+1]-self.times[j])
        b = a + share*(self.amps[j+1]-a)
        return self.prefix[j] + length*(a+b)

    def mean_amp(self, start):
        return Q(self.charge2(start+self.window)-self.charge2(start), 2*self.window*I_SCALE)

    def mark(self, t):
        return self.power.mean(t), self.mean_amp(t)

    def bounds(self, a, b, left, right):
        f0, i0 = left
        f3, i1 = right
        h = Q(b-a, 3)
        f1, f2 = self.power.mean(a+h), self.power.mean(b-h)
        c1 = (18*f1-9*f2-5*f0+2*f3)/6
        c2 = (18*f2-9*f1-5*f3+2*f0)/6
        coeff = (f0, c1, c2, f3)
        mid = self.mean_amp(Q(a+b, 2))
        quadratic = 2*(i0+i1-2*mid)
        linear = i1-i0-quadratic
        current = [i0, i1]
        if quadratic and 0 < (at := -linear/(2*quadratic)) < 1:
            current.append(i0+at*(linear+at*quadratic))
        return min(current), max(current), floor(MICRO*min(coeff)), ceil(MICRO*max(coeff))


def independent_view(result):
    return result | {"curves": {cap: {name: v for name, v in card.items() if name != "lower_witness"}
                                for cap, card in result["curves"].items()}}


def audit(plan, inputs, power_before, sizing_before, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()), "same matched-current first capture")
    _, recharge, entries, _, before = inputs
    old = {r["file"]: r for r in before["recharges"]}
    traces = []
    number = 0
    for i, entry in enumerate(entries):
        r = source_phase(entry, recharge["selection"])
        points = [(t, v, amp) for _, t, v, amp in r]
        need(len(points) == old[entry["name"]]["samples"]
             and [r[0][0], r[-1][0]] == old[entry["name"]]["csv_rows_inclusive"], "all literal recharge samples")
        series = LiteralMeans(points, recharge["window_ms"], recharge["maximum_observed_gap_ms"])
        traces.append(Trace(i, entry["cell"], points, series))
        number += len(points)
    expected = results(plan, traces, power_before, sizing_before, marker, literal_starts, reverse=True)
    need(emit(independent_view(expected)) == emit(independent_view(saved)),
         "literal polynomials and reversed sweep reproduce all power bounds")
    count = 0
    for v, card in saved["curves"].items():
        witness = card["lower_witness"]
        if witness is None:
            need(card["matched_power_enclosure_W"] is None, "no pair needs a lower witness")
            continue
        common = Q(witness["mean_current_A"])
        total = Q(0)
        cells = set()
        for record in witness["windows"]:
            trace = traces[record["trace_index"]]
            start, stop = map(Q, record["start_piece_ms"])
            need(start <= stop and not any(start < t < stop for t in trace.grid)
                 and any(a <= start <= stop <= b for a, b in literal_starts(trace.points, int(v), trace.model.window)),
                 "witness piece obeys all voltage and time constraints")
            piece = trace.piece(start, stop)
            lower = Q(piece.lower, MICRO)
            need(piece.min_amp <= common <= piece.max_amp and lower == Q(record["lower_power_W"]),
                 "shared exact average current with the certified power")
            total += lower
            cells.add(trace.cell)
        need(cells == {1, 2} and len(witness["windows"]) == 2 and total == Q(card["matched_power_enclosure_W"][0]),
             "one attaining archived piece per cell")
        count += 1
    return {"status": "PASS", "original_git_blobs_checked": len(traces), "charge_samples_checked": number,
            "rolling_pieces_checked": sum(saved["rolling_pieces"]), "voltage_settings_checked": len(saved["curves"]),
            "common_charge_witnesses_checked": count}
