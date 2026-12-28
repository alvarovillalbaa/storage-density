"""Reintegrate every terminal-work result using Simpson's rule and separate charge inversion."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import pairwise
import sys

from study import admit, arguments, bind, encoded, points, recorded

AH = 7200 * 1000 * 10000
WH = 21600 * 1000 * 10000**2


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def band(values):
    return tuple(map(Q, values))


def subtract(x, y):
    return x[0] - y[1], x[1] - y[0]


class Slice:
    def __init__(self, samples):
        self.samples = samples
        self.charge, self.work = [0], [0]
        for (t0, v0, i0), (t1, v1, i1) in pairwise(samples):
            h = t1 - t0
            dv, di = v1 - v0, i1 - i0
            self.charge.append(self.charge[-1] + h*(2*i0 + di))
            self.work.append(self.work[-1] + h*(6*v0*i0 + 3*(v0*di + i0*dv) + 2*dv*di))

    def prefix(self, j):
        return Q(self.charge[j], AH), Q(self.work[j], WH)

    def partial(self, j, f):
        t0, v0, i0 = self.samples[j]
        t1, v1, i1 = self.samples[j + 1]
        h = (t1 - t0)*f
        vf = v0 + f*(v1 - v0)
        current = i0 + f*(i1 - i0)
        return ((self.charge[j] + h*(i0 + current))/AH,
                (self.work[j] + h*(v0*i0 + (v0 + vf)*(i0 + current) + vf*current))/WH)

    def index(self, level):
        return next((k for k, (_, v, _) in enumerate(self.samples) if v <= level*10000), None)

    def crossing(self, level):
        k = self.index(level)
        if k is None:
            return None
        if k == 0:
            return Q(0), Q(0)
        v0, v1 = self.samples[k-1][1], self.samples[k][1]
        return self.partial(k-1, (v0 - level*10000)/(v0 - v1))

    def envelope(self, level, delta):
        a, b = self.index(level + delta), self.index(level - delta)
        if a is None or b is None:
            return None
        return tuple(zip(self.prefix(max(0, a - 1)), self.prefix(b), strict=True))

    def at_charge(self, value):
        idx = bisect_left(self.charge, value*AH)
        if self.charge[idx] == value*AH:
            exact = self.prefix(idx)[1]
            return exact, exact
        j = idx - 1
        lo, hi = Q(0), Q(1)
        for _ in range(62):
            mid = (lo + hi)/2
            qmid, work = self.partial(j, mid)
            if qmid == value:
                return work, work
            if qmid < value:
                lo = mid
            else:
                hi = mid
        qlo, elo = self.partial(j, lo)
        qhi, ehi = self.partial(j, hi)
        expect(qlo < value < qhi, "independent charge bracket")
        return elo, ehi

    def voltages(self, q):
        low = max(0, bisect_right(self.charge, q[0]*AH) - 1)
        high = bisect_left(self.charge, q[1]*AH)
        vs = [v for _, v, _ in self.samples[low:high+1]]
        return Q(min(vs), 10000), Q(max(vs), 10000)


def certify(left, right, qa, qb, ea, eb, outcome):
    common = min(qa[0], qb[0]), min(qa[1], qb[1])
    loss = subtract(ea, eb)
    expect(band(outcome["common_charge_Ah"]) == common and band(outcome["energy_loss_Wh"]) == loss,
           "matched charge and directly integrated total work")
    vlo, vhi = subtract(left.at_charge(common[0]), right.at_charge(common[0]))
    if common[1] > common[0]:
        min_slope, max_slope = subtract(left.voltages(common), right.voltages(common))
        vlo += min(0, min_slope*(common[1] - common[0]))
        vhi += max(0, max_slope*(common[1] - common[0]))
    voltage = band(outcome["voltage_contribution_Wh"])
    expect(voltage[0] <= vlo <= vhi <= voltage[1], "matched voltage bounds enclose independent quadrature")
    raw_reach = subtract(loss, voltage)
    reach = (max(0, raw_reach[0]) if qa[0] >= qb[1] else raw_reach[0],
             min(0, raw_reach[1]) if qb[0] >= qa[1] else raw_reach[1])
    expect(band(outcome["charge_reach_contribution_Wh"]) == reach and outcome["loss_certified"] == (loss[0] > 0)
           and outcome["charge_dominance_certified"] == (loss[0] > 0 and reach[0] > voltage[1]),
           "charge remainder and certificate flags")


def verify(plan, manifest, saved):
    sources = points(plan, manifest)
    slices, stops, windows = {}, {}, {}
    delta = Q(plan["threshold_sensitivity_V"])
    n_contacts = n_bands = n_paired = n_paired_bands = 0
    for row, record in zip(manifest, saved["observations"], strict=True):
        key = row["cell"], row["label_rate_C"]
        expect((record["cell"], record["label_rate_C"], record["source"]) == (*key, row["name"]), "preserved source roles")
        samples = sources[row["name"]]
        trace = slices[key] = Slice(samples)
        duration = Q(samples[-1][0]-samples[0][0], 1000)
        charge, work = trace.prefix(len(samples)-1)
        expect(record["samples"] == len(samples) and Q(record["duration_s"]) == duration
               and Q(record["mean_discharge_A"]) == 3600*charge/duration
               and Q(record["observed_phase_end_charge_Ah"]) == charge
               and Q(record["observed_phase_end_work_Wh"]) == work, "reconstructed phase totals")
        ref = plan["reference_cutoff_V"]
        ref_work = trace.crossing(Q(ref))[1]
        ref_band = trace.envelope(Q(ref), delta)[1]
        for level in plan["cutoffs_V"]:
            hit = stops[key, level] = trace.crossing(Q(level))
            window = windows[key, level] = trace.envelope(Q(level), delta)
            contact = record["contacts"][level]
            expect((hit is None) == (contact["status"] == "RIGHT_CENSORED"), "censoring preserved")
            if hit is None:
                expect(contact["charge_Ah"] is None and contact["work_Wh"] is None, "censored stop has no nominal work")
            else:
                q, e = hit
                expect(band((contact["charge_Ah"], contact["work_Wh"])) == hit
                       and Q(contact["fraction_of_reference_work"]) == e/ref_work
                       and Q(contact["listed_mass_specific_work_Wh_kg"]) == e/Q(plan["listed_cell_mass_kg"]),
                       "independent first-contact work and charge")
                n_contacts += 1
            if window is None:
                expect(contact["sensitivity"] is None and contact["fraction_sensitivity"] is None, "unbounded sensitivity margin")
            else:
                actual = contact["sensitivity"]
                expect((band(actual["charge_Ah"]), band(actual["work_Wh"])) == window, "sample-plus-threshold enclosure")
                low, high = window[1]
                ratio = (1, 1) if level == ref else (low/ref_band[1], high/ref_band[0])
                expect(band(contact["fraction_sensitivity"]) == ratio, "same-trace reference work ratio")
                n_bands += 1
    received = {(row["cell"], row["cutoff_V"]) for row in saved["pairs"]}
    expected = {(cell, cutoff) for cell in plan["cell_ids"] for cutoff in plan["cutoffs_V"]}
    expect(received == expected and len(received) == len(saved["pairs"]), "full registered pair denominator")
    for record in saved["pairs"]:
        cell, level = record["cell"], record["cutoff_V"]
        a, b = ((cell, rate) for rate in plan["label_rates_C"])
        first, second = stops[a, level], stops[b, level]
        if first is None or second is None:
            expect(record["nominal"] is None, "censored nominal comparison retained")
        else:
            qa, ea = first
            qb, eb = second
            certify(slices[a], slices[b], (qa, qa), (qb, qb), (ea, ea), (eb, eb), record["nominal"])
            n_paired += 1
        first, second = windows[a, level], windows[b, level]
        if first is None or second is None:
            expect(record["sensitivity"] is None, "censored comparison envelope retained")
        else:
            qa, ea = first
            qb, eb = second
            certify(slices[a], slices[b], qa, qb, ea, eb, record["sensitivity"])
            n_paired_bands += 1
    return {"status": "PASS", "traces": len(slices), "samples_reintegrated": sum(map(len, sources.values())),
            "observed_contacts": n_contacts, "bounded_contact_windows": n_bands, "planned_contacts": 24,
            "nominal_decompositions": n_paired, "bounded_decompositions": n_paired_bands, "planned_decompositions": 12}


if __name__ == "__main__":
    args = arguments(False)
    plan, manifest, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    saved = recorded(marker, args.study_sha256)
    expect(all(saved[k] == v for k, v in marker.items()), "captured study identity")
    sys.stdout.buffer.write(encoded(verify(plan, manifest, saved) | {"study_sha256": args.study_sha256}))
