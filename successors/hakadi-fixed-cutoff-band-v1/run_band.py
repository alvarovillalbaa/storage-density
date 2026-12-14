"""Produce source-based power and work admission bands for fixed cutoffs."""

import argparse
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
WORKSPACE = OWNER.parent
PARENT = HERE.with_name("hakadi-persistence-power-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-persistence-power-verification.json"
REQUEST = WORKSPACE / "energy-orchestration/successors/solar-hakadi-fixed-cutoff-v1/request.json"
PERSISTENCE = WORKSPACE / "energy-orchestration/docs/results/2026/12-02/solar-hakadi-persistence-verification.json"
BASE_REQUEST = WORKSPACE / "energy-orchestration/successors/solar-hakadi-continuous-cutoff-v1/request.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_band.py", "audit_band.py")
NANO = Q(1, 10**9)
MICRO = Q(1, 10**6)

sys.path.insert(0, str(PARENT))
parent = runpy.run_path(str(PARENT / "run_cutoff.py"))
claim, digest, encoded, load, require = (parent[k] for k in ("claim", "digest", "encoded", "load", "require"))


def bind():
    plan, req = load(HERE / "protocol.json"), load(REQUEST)
    pin = plan["parent_receipt_sha256"]
    proof = load(RECEIPT)
    require(pin == digest(RECEIPT) and proof["status"] == proof["independent_audit"]["status"] == "PASS"
            and proof["byte_identical_replay"], "pinned accepted trace-power proof")
    require(digest(PERSISTENCE) == req["parent_sha256"] and digest(BASE_REQUEST) == req["base_request_sha256"],
            "pinned TalTech request lineage")
    baseline = load(PERSISTENCE)
    require(baseline["status"] == "PASS" and all(req["counts_by_rate_C"][rate] == [n, n+1]
            for rate, row in baseline["rates"].items() for n in (row["minimum_strings"],)), "request uses prior minima and one more")
    inputs = {WORKSPACE / name: value for name, value in proof["files_sha256"].items()}
    for path, expected in inputs.items():
        require(path.resolve() == path and path.is_relative_to(WORKSPACE) and digest(path) == expected, "confined pinned producer input")
    context = parent["bind"]()
    prior, model, base, series, samples, _, method = context
    require(load(BASE_REQUEST) == base and load(PARENT / "freeze.json") == method
            and digest(PARENT / "freeze.json") == proof["freeze_sha256"]
            and digest(PARENT / "results/study.json") == proof["study_sha256"], "same parent freeze and result")
    require(req["persistence_interval_equivalent_ms"] == [min(prior["persistence_equivalent_ms"]), max(prior["persistence_equivalent_ms"])]
            and req["producer_search_uV"] == 1, "same duration domain and microvolt search")
    inputs.update({p: digest(p) for p in (REQUEST, BASE_REQUEST, PERSISTENCE, RECEIPT)})
    freeze = {"study": plan["study"], "request_sha256": digest(REQUEST), "parent_receipt_sha256": pin,
              "binding_sha256": {str(p.relative_to(WORKSPACE)): value for p, value in inputs.items()},
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, req, prior, model, base, series, samples, load(PARENT / "results/study.json"), freeze


def crossing(domain, kind, needed, probe):
    # Search in the direction in which resource availability improves.
    start, stop = domain if kind == "power" else domain[::-1]

    def signs(point):
        lo, hi = probe(point)["resource"]
        return -1 if hi < needed else 1 if lo >= needed else 0

    require(signs(start) == -1 and signs(stop) == 1, "strict fail and feasible ends bracket the threshold")
    indeterminate = None
    while abs(stop-start) > 1:
        mid = (start+stop)//2
        state = signs(mid)
        if state < 0:
            start = mid
        elif state > 0:
            stop = mid
        else:
            indeterminate = mid
            break
    return {"fail_uV": start, "pass_uV": stop, "indeterminate_uV": indeterminate}


def compute(plan, req, prior, model, base, series, samples, old, marker):
    domain = tuple(int(Q(value)/MICRO) for value in base["cutoff_domain_V"])
    low_ms, high_ms = req["persistence_interval_equivalent_ms"]
    shift = Q(model["maximum_initial_advance_mAh"], 1000)
    padding = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    eta = Q(base["discharge_efficiency"])
    archive = {}
    for rate, counts in sorted(req["counts_by_rate_C"].items()):
        traces, work, current = parent["curves_for"](samples, rate, model["charge_inversion_bits"])
        curves = [parent["Curve"](trace, w, prior["voltage_inversion_bits"]) for trace, w in zip(traces, work, strict=True)]
        require(current == Q(series["rates"][rate]["reference_shared_current_A"]), "same archived current")
        reach = [curve.stop(domain[1]*MICRO+padding, Q(0)) for curve in curves]
        gaps = [trace.local_voltage_range(0, shift)[0]-trace.local_voltage_range(q, trace.prefix_at(len(trace.points)-1)[0])[1]
                for trace, q in zip(traces, reversed(reach), strict=True)]
        require(min(reach) > shift and min(gaps) > 0
                and gaps == list(map(Q, old["rates"][rate]["opening_derivative_margins_V"])), "same maximum-advance proof")
        probes = {"power": {}, "work": {}}

        @cache
        def power(cut):
            stops = [curve.stop(cut*MICRO-padding, high_ms*current/3600000) for curve in curves]
            bracket, witness = parent["paired_voltage"](curves, stops, shift)
            row = {"stop_Ah": stops, "resource": parent["enclosure"](tuple(current*v for v in bracket), NANO),
                   "witness_Ah": witness}
            probes["power"][str(cut)] = row
            return row

        @cache
        def energy(cut):
            stops = [curve.stop(cut*MICRO+padding, low_ms*current/3600000) for curve in curves]
            bracket = parent["terminal_work"](stops, Q(0), shift, work)
            row = {"stop_Ah": stops, "resource": parent["enclosure"](bracket, NANO)}
            probes["work"][str(cut)] = row
            return row

        stock, = [Q(row["required_AC_Wh"]) for row in base["queries"] if row["rate"] == rate and row["stock_role"] == "witnessed"]
        cases = {}
        for n in counts:
            scale = NANO*eta*n
            cases[str(n)] = {"power": crossing(domain, "power", Q(base["AC_discharge_W"])/scale, power),
                             "work": crossing(domain, "work", stock/scale, energy)}
        power.cache_clear()
        energy.cache_clear()
        archive[rate] = {"reference_current_A": current, "counts": cases, "probes": probes}
    return marker | {"units": plan["units"], "request_sha256": digest(REQUEST), "rates": archive}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh fixed-cutoff bands")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned cutoff-band method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, compute(*inputs, marker))
        print(digest(result))
        return
    require(digest(result) == args.study_sha256 and load(first) == marker, "pinned first cutoff-band result")
    if args.action == "replay":
        require(result.read_bytes() == encoded(compute(*inputs, marker)), "byte-identical cutoff-band replay")
        print(args.study_sha256)
    else:
        from audit_band import audit
        proof = audit(*inputs, load(result), marker)
        sys.stdout.buffer.write(encoded(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
