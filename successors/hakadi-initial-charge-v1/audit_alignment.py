"""Check charge-alignment signs with independent inverse and work quadrature."""

from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from math import isqrt
import sys

from run_alignment import MODES, admit, arguments, bind, encoded, recorded, require
from audit_cutoff import first_hits, read_samples
from audit import AH, Slice


class Quadrature(Slice):
    def at_charge(self, value):
        target = value * AH
        j = bisect_left(self.charge, target)
        require(0 <= target <= self.charge[-1], "charge remains on recorded support")
        if target == self.charge[j]:
            work = self.prefix(j)[1]
            return work, work
        start, _, current = self.samples[j - 1]
        stop, _, final_current = self.samples[j]
        residual = target - self.charge[j - 1]
        linear = (stop - start) * 2 * current
        quadratic = (stop - start) * (final_current - current)
        root = linear**2 + 4 * quadratic * residual
        scale = 1 << 65
        radical = isqrt(root.numerator * scale**2 // root.denominator)
        left = 2 * residual * scale / (linear * scale + radical + 1)
        right = min(Q(1), 2 * residual * scale / (linear * scale + radical))
        q0, w0 = self.partial(j - 1, left)
        q1, w1 = self.partial(j - 1, right)
        require(0 <= left <= right <= 1 and q0 <= value <= q1, "signed square-root enclosure and independent Simpson integrals")
        return w0, w1


def evaluator(traces, contacts, lower, shift):
    initial = traces[0].at_charge(shift)
    first, second = contacts

    @cache
    def work(rate, q):
        return traces[rate].at_charge(q)

    def evaluate(a, b):
        q1, end1 = traces[0].prefix(max(0, first[a - lower] - 1))
        q2, end2 = traces[1].prefix(second[b - lower])
        common = min(q1 - shift, q2)
        x, y = work(0, shift + common), work(1, common)
        loss = end1 - end2 - initial[1], end1 - end2 - initial[0]
        voltage = x[0] - initial[1] - y[1], x[1] - initial[0] - y[0]
        return loss, (loss[0] - 2 * voltage[1], loss[1] - 2 * voltage[0])

    return evaluate


def read_band(saved, states, start, end, counts):
    point, previous = start, None
    for lo, hi, a, b in saved["intervals"]:
        require(lo == point < hi <= end and (a, b) != previous, "ordered compact band")
        require(all(states[t - start] == (a, b) for t in range(lo, hi)), "same sign at every cutoff interval")
        counts["verified_interval_roles"] += hi - lo
        point, previous = hi, (a, b)
    require(point == end and saved["top_endpoint"] == list(states[-1]) and
            saved["guaranteed_intervals"] == [sum(x[k] for x in states[:-1]) for k in (0, 1)], "top endpoint and interval counts")
    counts["top_endpoints"] += 1


def parse_parent(table):
    states = [(loss, order == "CHARGE_REACH") for lo, hi, order, loss in table["left_closed_right_open"] for _ in range(lo, hi)]
    order, loss = table["upper_endpoint"]
    return states + [(loss, order == "CHARGE_REACH")]


def audit(plan, cutoff, source, roles, old, saved, marker):
    require(all(saved[k] == v for k, v in marker.items()) and saved["metrics"] == plan["endpoint_metrics"], "frozen result and metrics")
    raw = read_samples(roles, source)
    traces = {(r["cell"], r["label_rate_C"]): Quadrature(raw[r["name"]]) for r in roles}
    start, end = cutoff["nominal_cutoff_ticks"]
    radius, maximum = cutoff["offset_radius_ticks"], plan["maximum_shift_uAh"]
    bottom, top = start - radius, end + radius
    counts = Counter(source_samples=sum(map(len, raw.values())))
    both = {str(h): {} for h in plan["shift_allowances_mAh"]}
    for origin, result in zip(old["cells"], saved["cells"], strict=True):
        cell = origin["cell"]
        require(result["cell"] == cell, "same cell identity")
        pair = tuple(traces[cell, rate] for rate in source["label_rates_C"])
        contacts = [first_hits(trace.samples, bottom, top) for trace in pair]
        held = [v for trace, row in zip(pair, contacts, strict=True) for _, v, _ in trace.samples[:row[0] + 1]]
        require(min(held) > 0 and 2 * min(held) > max(held) and
                min(trace.prefix(max(0, row[-1] - 1))[0] for trace, row in zip(pair, contacts, strict=True)) > Q(maximum, 10**6),
                "independent shifted support and self/cross monotonicity")
        for h in plan["shift_allowances_mAh"]:
            measure = evaluator(pair, contacts, bottom, Q(h, 1000))
            defeats = [[], []]
            for e in range(bottom, top + 1):
                for k, (lo, hi) in enumerate(measure(e, e)):
                    require(lo > 0 or hi <= 0, "independent sign is decidable")
                    if hi <= 0:
                        defeats[k].append(e)
            visits = {mode: [] for mode in MODES}
            for t in range(start, end + 1):
                left, right = t - radius, t + radius
                shared = []
                for bad in defeats:
                    first = bisect_left(bad, left)
                    shared.append(first == len(bad) or bad[first] > right)
                independent = measure(right, left)
                require(all(lo > 0 or hi <= 0 for lo, hi in independent), "independent sign is decidable")
                visits["shared"].append(tuple(shared))
                visits["independent"].append(tuple(lo > 0 for lo, _ in independent))
            for mode, states in visits.items():
                if h == 0:
                    require(states == parse_parent(origin["modes"][mode]), "zero-shift parity with the first capture")
                read_band(result["bands_by_allowance_mAh"][str(h)][mode], states, start, end, counts)
                existing = both[str(h)].get(mode)
                both[str(h)][mode] = states if existing is None else [(a and c, b and d) for (a, b), (c, d) in zip(existing, states, strict=True)]

        for tick in cutoff["checkpoints_ticks"]:
            for mode in MODES:
                a, b = tick - radius, tick + radius
                admissible = [(b, a)] if mode == "independent" else [(t, t) for t in range(a, b + 1)]
                for k, metric in enumerate(plan["endpoint_metrics"]):
                    card = result["checkpoints"][str(tick)][mode][metric]
                    safe, fail = card["guarantee_through_uAh"], card["first_failure_witness"]
                    if safe is not None:
                        require(0 <= safe <= maximum, "bound lies on the registered domain")
                        evaluate = evaluator(pair, contacts, bottom, Q(safe, 10**6))
                        require(all(evaluate(x, y)[k][0] > 0 for x, y in admissible), "all feasible cutoff cells certify the lower endpoint")
                        counts["certified_lower_endpoints"] += 1
                    if fail:
                        n, (x, y) = fail["shift_uAh"], fail["effective_cutoffs_ticks"]
                        require((x, y) in admissible and n == (0 if safe is None else safe + 1) and n <= maximum,
                                "legal exact failure witness and enclosure width")
                        lo, hi = evaluator(pair, contacts, bottom, Q(n, 10**6))(x, y)[k]
                        left, right = map(Q, fail["value_Wh"])
                        require(left <= lo <= hi <= right <= 0, "tighter independent work confirms witnessed failure")
                        counts["failure_witnesses"] += 1
                    else:
                        require(safe == maximum, "right censoring only at the registered limit")
                    counts["checked_alignment_limits"] += 1
    for h, modes in both.items():
        for mode, states in modes.items():
            read_band(saved["joint_bands_by_allowance_mAh"][h][mode], states, start, end, counts)
    require(counts["checked_alignment_limits"] == 40, "complete two-specimen checkpoint grid")
    return {"status": "PASS", **counts}


if __name__ == "__main__":
    args = arguments(False)
    *inputs, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    report = audit(*inputs, recorded(marker, args.study_sha256), marker)
    sys.stdout.buffer.write(encoded(report | {"freeze_sha256": args.freeze_sha256, "study_sha256": args.study_sha256}))
