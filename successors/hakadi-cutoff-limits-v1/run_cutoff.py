"""Derive exact one-sided cutoff certificates from the audited voltage brackets."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import cache
from math import floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
WORKSPACE = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-continuous-cutoff-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-continuous-cutoff-verification.json"
VERIFIER = OWNER / "tools/verify_hakadi_cutoff_limits_export.py"
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"
sys.path.insert(0, str(PREVIOUS))
from run_cutoff import SCALE, bind as bind_previous, claim, curves_for, digest, enclosure, encoded, load, require
from audit import Slice
from audit_series import check


def bind():
    plan = load(HERE / "protocol.json")
    receipt = load(RECEIPT)
    require(plan["predecessor_receipt_sha256"] == digest(RECEIPT)
            and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
            "pinned predecessor proof")
    parents = {WORKSPACE / name: pin for name, pin in receipt["files_sha256"].items()}
    require(all(digest(p) == h for p, h in parents.items()), "verified precursor payload")
    _, model, req, _, samples, previous_method = bind_previous()
    require(load(PREVIOUS / "freeze.json") == previous_method
            and digest(PREVIOUS / "freeze.json") == receipt["freeze_sha256"], "same continuous-cutoff freeze")
    result = PREVIOUS / "results/study.json"
    require(digest(result) == receipt["study_sha256"], "pinned continuous-cutoff result")
    source = load(result)
    require(source["freeze_sha256"] == receipt["freeze_sha256"], "same audited continuous-cutoff result")
    parents.update({p: digest(p) for p in (RECEIPT, VERIFIER)})
    files = ("README.md", "protocol.json", "run_cutoff.py")
    return plan, model, req, source, samples, {
        "study": plan["study"],
        "binding_sha256": {str(p.relative_to(WORKSPACE)): h for p, h in parents.items()},
        "files_sha256": {p: digest(HERE / p) for p in files},
    }


def indexed_contact(trace, level, strict):
    scaled = level * SCALE
    bisect = bisect_left if strict else bisect_right
    index = bisect(trace.levels, scaled) - 1
    require(index >= 0, "observed indexed cutoff")
    j = trace.first_stops[index]
    require(j > 0, "first contact after opening")
    v0, v1 = trace.points[j-1][1], trace.points[j][1]
    return j, trace.partial(j-1, (v0-scaled)/(v0-v1))


def literal_contact(trace, level, strict):
    volts = (level*10000).numerator
    require((level*10000).denominator == 1, "native voltage level")
    j = next(i for i, (_, v, _) in enumerate(trace.samples) if v <= volts-int(strict))
    require(j > 0, "literal crossing after opening")
    v0, v1 = trace.samples[j-1][1], trace.samples[j][1]
    return j, trace.partial(j-1, Q(v0-volts, v0-v1))


def work_limit(traces, prefix, contact, level, shift, strict):
    contacts = [contact(t, level, strict) for t in traces]
    indices = [j for j, _ in contacts]
    ends = [row for _, row in contacts]
    require(min(q for q, _ in ends) > shift, "contact follows all permitted advances")
    directions = []
    for advance in ((shift, 0), (0, shift)):
        taken = min(q - s for (q, _), s in zip(ends, advance))
        total_min = total_max = Q(0)
        for at, (q, work), s in zip(prefix, ends, advance):
            low, high = (work, work) if taken + s == q else at(taken + s)
            open_low, open_high = at(s)
            total_min += low - open_high
            total_max += high - open_low
        directions.append((total_min, total_max))
    return indices, ends, tuple(map(min, zip(*directions)))


def exact_certificates(context, marker, saved=None):
    plan, model, req, previous, samples, _ = context
    demand = Q(req["AC_discharge_W"])
    eta = Q(req["discharge_efficiency"])
    radius = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    shift = Q(model["maximum_initial_advance_mAh"], 1000)
    tick = Q(model["work_quantum_Wh"])
    voltage_tick = Q(plan["sample_voltage_quantum_V"])
    results = {}
    checked = 0
    for rate, series in previous["rates"].items():
        case, = (c for c in series["cases"] if c["query"]["search_derating"])
        q = case["query"]
        row = {"rate": rate, "strings": q["strings"], "status": "unresolved", "candidate_effective_cutoff_V": None}
        results[rate] = row
        current = Q(series["reference_shared_current_A"])
        d0, d1 = map(Q, case["maximum_common_derating_fraction"])
        factor = 2*current*q["strings"]*eta
        # Inside the observed bracket the power constraint binds at both ends.
        left, right = (radius + demand/(factor*(1-d)) for d in (d0, d1))
        initial, final = map(Q, req["cutoff_domain_V"])
        require(initial < left < right < final and right-left < voltage_tick and d1 < 1, "single sample level at most")
        level = (floor((left+radius)/voltage_tick)+1)*voltage_tick
        if level > right+radius:
            continue
        cutoff = level - radius
        k = demand/(factor*(cutoff-radius))
        charge_limit = Q(q["required_AC_Wh"])
        if saved is None:
            traces, prefix, verified_current = curves_for(samples, rate, model["charge_inversion_bits"])
            require(current == verified_current, "same reference current")
            contact = indexed_contact
        else:
            traces = [Slice(samples[rate, cell]) for cell in (1, 2)]
            prefix = [cache(t.at_charge) for t in traces]
            contact = literal_contact
        for stage, strict in (("equal", False), ("left_limit", True)):
            indices, ends, work = work_limit(traces, prefix, contact, level, shift, strict)
            band = enclosure(work, tick)
            if saved is not None:
                band = saved["rates"][rate][stage]["terminal_work_nWh"]
                check(band, work, tick)
                checked += 1
            multiplier = tick*k*q["strings"]*eta
            row[stage] = {"first_contact_sample_indices": indices, "contact_charge_Ah": [x[0] for x in ends],
                          "terminal_work_nWh": band, "stock_AC_Wh_at_boundary_factor": [w*multiplier for w in band]}
        row["candidate_effective_cutoff_V"] = level
        row["nominal_cutoff_V"] = cutoff
        if row["equal"]["stock_AC_Wh_at_boundary_factor"][1] < charge_limit < row["left_limit"]["stock_AC_Wh_at_boundary_factor"][0]:
            require(d0 <= 1-k <= d1, "exact supremum within prior bracket")
            row.update(status="unattained_supremum", maximum_common_derating_supremum=1-k)
    output = marker | {"rates": results}
    if saved is not None:
        require(encoded(output) == encoded(saved), "literal contacts and exact decision agree")
        return {"status": "PASS", "work_limits_checked": checked,
                "unattained_suprema": sum(v["status"] == "unattained_supremum" for v in results.values())}
    return output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    context = bind()
    method = context[-1]
    if args.action == "seal":
        require(not OUT.exists(), "fresh one-sided cutoff study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned one-sided method")
    mark = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, mark)
    else:
        require(load(first) == mark and digest(result) == args.study_sha256, "pinned first one-sided outcome")
    if args.action == "audit":
        audit = exact_certificates(context, mark, load(result))
        print(encoded(audit | {"study_sha256": args.study_sha256}).decode(), end="")
        return
    output = exact_certificates(context, mark)
    if args.action == "capture":
        claim(result, output)
    else:
        require(result.read_bytes() == encoded(output), "byte-identical one-sided replay")
    print(digest(result))


if __name__ == "__main__":
    main()
