"""Use the first attempt's complete partitions to certify both dome closures."""

import argparse
from fractions import Fraction as Q
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-temperature-transfer-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-temperature-transfer-initial-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_temperature as prior
from study import Interval as I, claim, digest, encode, need, read


def bind():
    version = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = version["initial_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "accepted initial attempt")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path,want in paths.items():
        src = OWNER / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,"confined verified parent bytes")
    plan,fits,method = prior.bind()
    need(read(prior.FREEZE) == method and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and digest(prior.STUDY) == receipt["study_sha256"],"same frozen coverage and model")
    files = ("README.md","protocol.json","run_peaks.py","audit_peaks.py")
    freeze = {"study": version["study"],"source_sha256": paths,
              "files_sha256": {name:digest(HERE/name) for name in files}}
    return plan,fits,read(prior.STUDY),freeze


def compare_peak(plan, poly, contacts, side, saved):
    a,b = contacts
    outer = a[0],b[1]
    cover = saved["derivative_cover"]
    if cover["pending"]:
        return {"status": "incomplete_initial_cover"}
    regions = [(outer[0],outer[0])]
    for sign,group in groupby(sorted(cover["leaves"]),key=lambda tag:cover["leaves"][tag]["sign"]):
        if sign == 0:
            parts = [prior.cell_range(outer,tag) for tag in group]
            regions.append((parts[0][0],parts[-1][1]))
    regions.append((outer[1],outer[1]))
    candidates = []
    for lo,hi in regions:
        mid = (lo+hi)/2
        value = I(prior.enclosure(poly,mid,mid).lo,prior.enclosure(poly,lo,hi).hi)
        candidates.append({"x": [lo,hi],"B": value.bounds()})
    result = {"candidates": candidates}
    winner = max(range(len(candidates)),key=lambda i:candidates[i]["B"][0])
    lower,upper = candidates[winner]["B"]
    if lower <= max(row["B"][1] for i,row in enumerate(candidates) if i != winner):
        return result | {"status": "maximum_unresolved"}
    left,right = candidates[winner]["x"]
    curvature = prior.enclosure(prior.derivative(prior.derivative(poly)),left,right)
    result.update({"maximum_x": [left,right],"maximum_second_derivative": curvature.bounds()})
    if not (a[1] < left < right < b[0] and curvature.hi < 0 and lower > 1):
        return result | {"status": "maximum_unresolved"}
    ref = Q(plan["reference_temperature_C"])
    offset = Q(plan["kelvin_offset"])
    excess = I(lower-1,upper-1)*I(ref+offset)
    benchmark = I(*plan["figure6"]["apex_C"][side])
    closure = I(ref)+excess
    return result | {"status": "closure_certified","maximum_B": [lower,upper],
                     "closure_C": closure.bounds(),"figure6_apex_C": benchmark.bounds(),
                     "closure_minus_apex_C": (closure-benchmark).bounds(),
                     "figure6_intersection": max(closure.lo,benchmark.lo) <= min(closure.hi,benchmark.hi),
                     "required_warming_slope": (excess/(benchmark-I(ref))).bounds()}


def build(plan, fits, first, marker):
    results = {}
    for name,fit in fits.items():
        poly = prior.cooling_polynomial(fit["coefficients"])
        a,b,c,d = fit["contacts"]
        gaps = {side:compare_peak(plan,poly,pair,side,first["fits"][name]["gaps"][side])
                for side,pair in (("left",(a,b)),("right",(c,d)))}
        compatible = None
        if all(g["status"] == "closure_certified" for g in gaps.values()):
            bands = [g["required_warming_slope"] for g in gaps.values()]
            compatible = max(v[0] for v in bands) <= min(v[1] for v in bands)
        results[name] = {"gaps": gaps,"required_common_slope_intersection": compatible}
    return marker | {"fits": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(),"fresh temperature successor")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned temperature successor method")
    marker = {"study": method["study"],"freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,build(*inputs,marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256,"pinned temperature successor outcome")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == STUDY.read_bytes(),"byte-identical temperature replay")
        print(digest(STUDY))
    else:
        from audit_peaks import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(STUDY),marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
