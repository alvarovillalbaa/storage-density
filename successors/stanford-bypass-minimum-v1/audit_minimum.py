"""Audit lower work by raw chords at exact and infinitesimally shifted times."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import cache
from itertools import groupby, pairwise
import json
import sys

from run_minimum import HERE, UPPER, bind, check, digest, frozen, read, row_id, settings

sys.path.insert(0, str(UPPER.with_name("stanford-bypass-headroom-v1")))
from audit_headroom import raw_conditions
sys.path.pop(0)


def admissible(curve, low, high):
    early, late = curve.cutoff(high), curve.cutoff(low)
    points = sorted({early, late} | {q for q in curve.refinement(late, low, high) if q >= early})
    spans = []

    def add(a, b, left_closed, right_closed):
        if spans and spans[-1][1] == a and (spans[-1][3] or left_closed):
            previous = spans.pop()
            spans.append((previous[0], b, previous[2], right_closed))
        else:
            spans.append((a, b, left_closed, right_closed))

    for a, b in pairwise(points):
        if curve.available(a, low, high):
            add(a, a, True, True)
        if curve.available((a + b) / 2, low, high):
            add(a, b, False, False)
    check(curve.available(late, low, high), "observed latest qualifying cutoff")
    add(late, late, True, True)
    return spans


def branches(curves, low, high, deadline):
    spans = {k: admissible(c, low, high) for k, c in curves.items()}
    starts = {k: [a[0] for a in choices] for k, choices in spans.items()}
    edges = sorted({Q(0), deadline} | {q for s in spans.values() for a, b, _, _ in s for q in (a, b) if q <= deadline})
    for j, right in enumerate(edges):
        points = (right,) if j == 0 else (edges[j - 1], right)
        for left in points:
            probe = (left + right) / 2
            removed, future = [], []
            for k, c in curves.items():
                if c.available(probe, low, high):
                    removed.append(k)
                    continue
                index = bisect_left(starts[k], probe)
                if index < len(starts[k]):
                    a, _, closed, _ = spans[k][index]
                    future.append((a, not closed, k))
            if removed:
                check(len(removed) + len(future) == len(curves), "independent complete first cut and survivors")
                yield right, left, tuple(removed), tuple(sorted(future))


class RawBus:
    def __init__(self, q, v):
        self.q, self.v = q, v
        self.energy = [Q(0)]
        for a, b, x, y in zip(q, q[1:], v, v[1:]):
            self.energy.append(self.energy[-1] + (b - a) * (x + y) / 2)
        self.below = {}

    def at(self, t):
        j = bisect_right(self.q, t) - 1
        if self.q[j] == t:
            return self.v[j], j
        a, b = self.q[j:j + 2]
        x, y = self.v[j:j + 2]
        return (x * (b - t) + y * (t - a)) / (b - a), j

    def integral(self, t):
        v, j = self.at(t)
        return self.energy[j] + (t - self.q[j]) * (self.v[j] + v) / 2

    def germ(self, time):
        t, shift = time
        v, j = self.at(t)
        if not shift:
            return v, Q(0)
        if shift < 0 and t == self.q[j]:
            j -= 1
        return v, shift * (self.v[j + 1] - self.v[j]) / (self.q[j + 1] - self.q[j])

    def service(self, start, end, threshold):
        if self.germ(start) <= (threshold, 0):
            return Q(0), start[0], True
        if threshold not in self.below:
            self.below[threshold] = [(q, 0) for q, v in zip(self.q, self.v) if v <= threshold]
        lows = self.below[threshold]
        j = bisect_right(lows, start)
        candidate = lows[j] if j < len(lows) and lows[j] < end else end
        right = candidate[0]
        x = self.germ(candidate)
        stopped = x <= (threshold, 0)
        stop = right
        if stopped and right > start[0]:
            previous = (bisect_right if candidate[1] > 0 else bisect_left)(self.q, right) - 1
            left = max(start[0], self.q[previous])
            if left < right:
                v = self.at(left)[0]
                stop = left if v == threshold else (left * (threshold - x[0]) + right * (v - threshold)) / (v - x[0])
        amount = self.integral(stop) - self.integral(start[0])
        return amount, stop, stopped


def raw_buses(curves):
    @cache
    def get(active):
        # A right germ at the latest modeled time still needs its raw chord.
        end = min(curves[k].q[-1] for k in active)
        knots = sorted({end} | {q for k in active for q in curves[k].q if q < end})
        return RawBus(knots, [sum(curves[k].value(q) for k in active) for q in knots])

    return get


def ledger(all_cells, get, event, floor, drop):
    right, left, removed, future = event
    phase = (right, -int(left < right))
    active = set(all_cells) - set(removed)
    influenced = False
    gain = Q(0)
    for (cut, opened), group in groupby(future, key=lambda x: (x[0], x[1])):
        after = (cut, int(opened))
        loss = (len(all_cells) - len(active)) * drop
        work, through, stop = get(tuple(sorted(active))).service(phase, after, floor + loss)
        gain += work - loss * (through - phase[0])
        if stop:
            return gain, through, influenced
        phase = after
        influenced = influenced or opened
        active.difference_update(k for _, _, k in group)
    check(not active, "all remaining cells reach observed cutoffs")
    return gain, phase[0], influenced


def check_row(curves, saved, before, sign, top, design, counters):
    low = Q(design["cell_floor_V"])
    late = {k: c.cutoff(low) for k, c in curves.items()}
    profiles = raw_buses(curves)

    @cache
    def events(w):
        return list(branches(curves, low, low + 2 * Q(w), min(late.values())))

    for w, f, d in settings(design):
        arm = saved["by_bias_V"][w][f][d]
        hi = top["by_bias_V"][w][f][d]
        old = before["by_error_V"][w]["arms"][f][d]
        head = sign["by_bias_V"][w]["drops_V"][d]
        label = head["floors_V"][f]["label"]
        amount = Q(arm["infimum_Wh"])
        check(arm["headroom_label"] == label == hi["headroom_label"] and arm["supremum_Wh"] == hi["supremum_Wh"] and
              arm["prior_lower_Wh"] == old["paired_gain_Wh"][0] and
              Q(arm["best_lower_corner_Wh"]) == min(Q(old[k]) for k in ("early_corner_gain_Wh", "late_corner_gain_Wh")),
              "pinned earlier bounds and classifications")
        if label != "guaranteed_gain":
            check(Q(f) >= Q(head["supremum_V"]) or Q(f) > Q(head["infimum_V"]) or
                  (Q(f) == Q(head["infimum_V"]) and head["infimum_attained"]), "pinned attained-zero proof")
            check(arm["certificate"] == "headroom_zero" and amount == 0 and arm["attained"], "exact zero infimum")
            counters["headroom_zero_arms"] += 1
        else:
            check(arm["certificate"] == "earliest_cut_path", "new sharp work certificate")
            target = (Q(arm["first_Ah"]), Q(arm["first_span_left_Ah"]), tuple(arm["removed"]),
                      tuple((Q(q), opened, k) for q, opened, k in arm["later_cut_limits"]))
            tripped = False
            minima = []
            for event in events(w):
                gain, stop, open_effect = ledger(curves, profiles, event, Q(f), Q(d))
                attained = event[0] == event[1] and not open_effect
                if event == target:
                    check(gain == amount and attained == arm["attained"] and stop == Q(arm["through_Ah"]) and
                          open_effect == arm["influential_open_cut"], "independent extremizing schedule ledger")
                    tripped = True
                minima.append((gain, not attained))
                counters["audited_first_cut_strata"] += 1
            check(tripped and min(minima) == (amount, not arm["attained"]),
                  f"exact lower value and attainment {row_id(saved)} {w} {f} {d}")
            counters["computed_arms"] += 1
        counters["audited_arms"] += 1


def check_summary(result, design):
    for w, f, d in settings(design):
        rows = [r["by_bias_V"][w][f][d] for r in result["cases"]]
        low = [Q(r["infimum_Wh"]) for r in rows]
        former = [Q(r["prior_lower_Wh"]) for r in rows]
        improvement = [a - b for a, b in zip(low, former, strict=True)]
        check(all(Q(r["prior_lower_Wh"]) <= Q(r["infimum_Wh"]) <= Q(r["best_lower_corner_Wh"]) <= Q(r["supremum_Wh"])
                  for r in rows), "bound and uniform corner ordering")
        expected = {"mean_infimum_Wh": str(sum(low) / len(rows)), "mean_prior_lower_Wh": str(sum(former) / len(rows)),
                    "mean_tightening_Wh": str(sum(improvement) / len(rows)), "tightened": sum(x > 0 for x in improvement),
                    "positive_margin": sum(x > 0 for x in low), "unattained": sum(not r["attained"] for r in rows)}
        check(result["summary"][w][f][d] == expected, "exact aggregate statistics")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    design = read(HERE / "protocol.json")
    frozen(design, args.freeze_sha256)
    parent, series, _, guard, sign, top = bind(design)
    curves, samples = raw_conditions(series.RAW)
    output = HERE / "results"
    path = output / "study.json"
    result = read(path)
    check(read(output / "first-attempt.json") == {"exclusive": True, "freeze_sha256": args.freeze_sha256} and
          result["study"] == design["version"] and result["freeze_sha256"] == args.freeze_sha256 and
          set(map(row_id, result["cases"])) == curves.keys(), "same raw roster and frozen study output")
    counts = dict.fromkeys(("audited_arms", "computed_arms", "headroom_zero_arms", "audited_first_cut_strata"), 0)
    for row, a, b, c in zip(result["cases"], guard["cases"], sign["cases"], top["cases"], strict=True):
        check(row_id(row) == row_id(a) == row_id(b) == row_id(c), "same case order")
        check_row(curves[row_id(row)], row, a, b, c, parent, counts)
    check_summary(result, parent)
    check(counts["audited_arms"] == 288, "complete prior arm roster")
    print(json.dumps({"status": "PASS", "raw_samples": samples, "study_sha256": digest(path), **counts}, sort_keys=True))


if __name__ == "__main__":
    main()
