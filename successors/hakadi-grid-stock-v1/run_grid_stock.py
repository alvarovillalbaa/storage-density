"""Enclose the maximum robust work of power-admissible cutoff-grid settings."""

import argparse
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
WORKSPACE = OWNER.parent
PRIOR = HERE.with_name("hakadi-fixed-cutoff-band-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-fixed-cutoff-band-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_grid_stock.py", "audit_grid_stock.py")

sys.path.insert(0, str(PRIOR))
import run_band as bands
from run_band import MICRO, NANO, claim, digest, encoded, load, require


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    proof = load(RECEIPT)
    require(pin == digest(RECEIPT) and proof["status"] == proof["independent_audit"]["status"] == "PASS"
            and proof["byte_identical_replay"], "pinned exact fixed-cutoff bands")
    for path, expected in proof["files_sha256"].items():
        source = WORKSPACE / path
        require(source.resolve() == source and source.is_relative_to(WORKSPACE) and digest(source) == expected,
                f"pinned band evidence {path}")
    _, req, prior, model, base, series, samples, previous, method = bands.bind()
    result = PRIOR / "results/study.json"
    archived = load(result)
    require(digest(result) == proof["study_sha256"] and load(PRIOR / "freeze.json") == method
            and archived["freeze_sha256"] == proof["freeze_sha256"], "same frozen fixed-cutoff result")
    freeze = {"study": plan["study"], "parent_receipt_sha256": pin, "request_sha256": method["request_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return (plan, req, prior, model, base, series, samples, previous, archived), freeze


def calculate(plan, req, prior, model, base, series, samples, previous, archived, marker):
    producer = bands.parent
    epoch = tuple(req["persistence_interval_equivalent_ms"])
    domain = tuple(int(Q(value)/MICRO) for value in base["cutoff_domain_V"])
    shift = Q(model["maximum_initial_advance_mAh"], 1000)
    padding = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    eta = Q(base["discharge_efficiency"])
    rows = []
    for rate, counts in sorted(req["counts_by_rate_C"].items()):
        traces, work, current = producer["curves_for"](samples, rate, model["charge_inversion_bits"])
        curves = [producer["Curve"](t, w, prior["voltage_inversion_bits"]) for t, w in zip(traces, work, strict=True)]
        require(Q(series["rates"][rate]["reference_shared_current_A"]) == current, "same reconstructed cell current")
        reach = [curve.stop(domain[1]*MICRO+padding, Q(0)) for curve in curves]
        gaps = [trace.local_voltage_range(0, shift)[0]-trace.local_voltage_range(q, trace.prefix_at(len(trace.points)-1)[0])[1]
                for trace, q in zip(traces, reversed(reach), strict=True)]
        require(min(reach) > shift and min(gaps) > 0 and gaps == list(map(Q, previous["rates"][rate]["opening_derivative_margins_V"])),
                "worst opening advance holds throughout the grid domain")

        @cache
        def power(cut):
            stops = [curve.stop(cut*MICRO-padding, epoch[1]*current/3600000) for curve in curves]
            bracket, witness = producer["paired_voltage"](curves, stops, shift)
            return producer["enclosure"](tuple(current*v for v in bracket), NANO), witness

        @cache
        def energy(cut):
            stops = [curve.stop(cut*MICRO+padding, epoch[0]*current/3600000) for curve in curves]
            return producer["enclosure"](producer["terminal_work"](stops, Q(0), shift, work), NANO)

        for count, grid, tolerance in product(counts, req["programmed_cutoff_grids_mV"], req["extra_common_offset_halfwidths_uV"]):
            boundary = archived["rates"][rate]["counts"][str(count)]["power"]
            step = grid*1000
            cutoff = ((boundary["pass_uV"]+tolerance+step-1)//step)*step
            low, high = cutoff-tolerance, cutoff+tolerance
            require(domain[0] <= low-step <= boundary["fail_uV"] < boundary["pass_uV"] <= low <= high <= domain[1],
                    "preceding grid point fails and selected grid point passes")
            power_at_low, witness = power(low)
            require(power_at_low[0]*NANO*eta*count >= Q(base["AC_discharge_W"]), "literal adequate power at the selected setting")
            rows.append({"rate_C": rate, "strings": count, "grid_mV": grid, "extra_halfwidth_uV": tolerance,
                         "programmed_cutoff_uV": cutoff, "terminal_power_nW": power_at_low,
                         "terminal_work_nWh": energy(high), "power_witness_Ah": witness})
        power.cache_clear()
        energy.cache_clear()
    return marker | {"units": plan["units"], "request_sha256": digest(bands.REQUEST),
                     "persistence_interval_equivalent_ms": list(epoch), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh grid stock study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned grid stock method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, calculate(*inputs, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first grid stock result")
    if args.action == "replay":
        require(result.read_bytes() == encoded(calculate(*inputs, marker)), "byte-identical grid stock replay")
        print(args.study_sha256)
    else:
        from audit_grid_stock import audit
        proof = audit(*inputs, load(result), marker)
        sys.stdout.buffer.write(encoded(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
