"""Transfer two frozen excess energies and enclose both gap closures."""

import argparse
from collections import deque
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
QUINTIC = HERE.with_name("lfp-gap-topology-v1")
QUARTIC = HERE.with_name("lfp-quartic-tolerance-v1")
RECEIPTS = OWNER / "docs/results/2026/12-03"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(QUINTIC))
from study import Interval as I, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    sources = {}
    for kind, name, prior in (
        ("quartic", "lfp-quartic-tolerance-verification.json", QUARTIC),
        ("quintic", "lfp-gap-topology-verification.json", QUINTIC),
    ):
        path = RECEIPTS / name
        receipt = read(path)
        pin = plan[f"{kind}_verification_sha256"]
        need(pin == digest(path) and receipt["exact_replay"] and receipt["gitless"]
             and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "accepted parent receipt")
        for key, value in (receipt["files_sha256"] | {str(path.relative_to(OWNER)): pin}).items():
            src = OWNER / key
            need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == value
                 and sources.get(key, value) == value, "confined consistent ancestor")
            sources[key] = value
        need(digest(prior/"results/study.json") == receipt["study_sha256"]
             and digest(prior/"freeze.json") == receipt["freeze_sha256"], "same frozen fit")
    protocol = read(QUINTIC/"protocol.json")
    source = protocol["source"]
    need(source["sha256"] == plan["figure6"]["source_sha256"]
         and source["pdf_page_one_based"] == plan["figure6"]["pdf_page_one_based"]
         and Q(source["temperature_C"]) == Q(plan["reference_temperature_C"]), "same figure and reference row")
    q4 = read(QUARTIC/"results/study.json")
    q5 = read(QUINTIC/"results/study.json")
    need(q4["status"] == "root_bracketed" and q4["witness"]["global_two_gap_envelope"]
         and q5["quintic_nominal"]["global_two_gap_envelope"], "both global fits at reference temperature")
    points = tuple(map(Q, protocol["nominal_x"]))
    rlow, rhigh = map(Q, q4["radius_interval"])
    fits = {
        "quartic": {"coefficients": q4["witness"]["coefficients_p2_through_p4"],
                    "contacts": tuple((x-rhigh,x-rlow) for x in points)},
        "quintic": {"coefficients": q5["quintic_nominal"]["coefficients_p2_through_p5"],
                    "contacts": tuple((x,x) for x in points)},
    }
    files = ("README.md","protocol.json","run_temperature.py","audit_temperature.py")
    method = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE/name) for name in files}}
    return plan, fits, method


def cooling_polynomial(coefficients):
    B = [I(0) for _ in range(len(coefficients)+2)]
    for k, band in enumerate(coefficients, 2):
        curvature = I(k*(k-1))*I(*band)
        B[k-1] -= curvature
        B[k] += curvature
    return B


def derivative(polynomial):
    return [I(k)*x for k,x in enumerate(polynomial) if k]


def enclosure(polynomial, a, b):
    n = len(polynomial)-1
    h = b-a
    minima, maxima = [], []
    for i in range(n+1):
        coeff = I(0)
        for j,c in enumerate(polynomial):
            weight = sum(Q(comb(i,k)*comb(j,k),comb(n,k))*a**(j-k)*h**k
                         for k in range(min(i,j)+1))
            coeff += I(weight)*c
        minima.append(coeff.lo)
        maxima.append(coeff.hi)
    return I(min(minima),max(maxima))


def derivative_cover(plan, deriv, outer):
    width = Q(plan["maximum_composition_cell_width"])
    queue = deque([("",outer)])
    saved = {}
    visited = 0
    while queue and visited < plan["maximum_visited_cells_per_gap"]:
        tag,(a,b) = queue.popleft()
        interval = enclosure(deriv,a,b)
        sign = 1 if interval.lo > 0 else -1 if interval.hi < 0 else 0
        visited += 1
        if sign or b-a <= width or len(tag) == plan["maximum_cover_depth"]:
            saved[tag] = {"sign": sign,"derivative": interval.bounds()}
        else:
            mid = (a+b)/2
            queue.extend(((tag+"0",(a,mid)),(tag+"1",(mid,b))))
    return {"visited": visited, "leaves": saved, "pending": [tag for tag,_ in queue]}


def cell_range(outer, tag):
    lo,hi = outer
    for bit in tag:
        mid = (lo+hi)/2
        lo,hi = (lo,mid) if bit == "0" else (mid,hi)
    return lo,hi


def compare_peak(plan, polynomial, contacts, tag):
    x,y = contacts
    outer, inner = (x[0],y[1]), (x[1],y[0])
    deriv = derivative(polynomial)
    cover = derivative_cover(plan,deriv,outer)
    signs = []
    ambiguous = []
    for cell,cert in sorted(cover["leaves"].items()):
        sign = cert["sign"]
        if not signs or sign != signs[-1]:
            signs.append(sign)
        if sign == 0:
            ambiguous.append(cell_range(outer,cell))
    result = {"derivative_cover": cover, "ordered_signs": signs}
    if cover["pending"] or signs != [1,0,-1]:
        return result | {"status": "derivative_unresolved"}
    left,right = ambiguous[0][0],ambiguous[-1][1]
    d2 = enclosure(derivative(deriv),left,right)
    result.update({"maximum_x": [left,right],"maximum_second_derivative": d2.bounds()})
    if not (inner[0] < left < right < inner[1] and d2.hi < 0):
        return result | {"status": "maximum_unresolved"}
    cap = enclosure(polynomial,left,right)
    midpoint = (left+right)/2
    value = I(enclosure(polynomial,midpoint,midpoint).lo,cap.hi)
    t0, offset = Q(plan["reference_temperature_C"]),Q(plan["kelvin_offset"])
    ref = I(*plan["figure6"]["apex_C"][tag])
    need(value.lo > 1 and ref.lo > t0, "warming above reference")
    upper_temperature = value*I(t0+offset)-I(offset)
    slope = (value-I(1))*I(t0+offset)/(ref-I(t0))
    mismatch = upper_temperature.lo > ref.hi or upper_temperature.hi < ref.lo
    return result | {"status": "closure_certified", "maximum_B": value.bounds(),
                     "closure_C": upper_temperature.bounds(),
                     "closure_minus_apex_C": (upper_temperature-ref).bounds(),
                     "figure6_apex_C": ref.bounds(), "figure6_intersection": not mismatch,
                     "required_warming_slope": slope.bounds()}


def build(plan, fits, marker):
    outcome = {}
    for name, fit in fits.items():
        polynomial = cooling_polynomial(fit["coefficients"])
        a,b,c,d = fit["contacts"]
        gaps = {tag: compare_peak(plan,polynomial,pair,tag)
                for tag,pair in (("left",(a,b)),("right",(c,d)))}
        compatible = None
        if all(g["status"] == "closure_certified" for g in gaps.values()):
            bands = [g["required_warming_slope"] for g in gaps.values()]
            compatible = max(b[0] for b in bands) <= min(b[1] for b in bands)
        outcome[name] = {"gaps": gaps, "required_common_slope_intersection": compatible}
    return marker | {"fits": outcome}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh temperature study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned temperature method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,build(*inputs,marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned temperature outcome")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == STUDY.read_bytes(), "byte-identical temperature replay")
        print(digest(STUDY))
    else:
        from audit_temperature import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(STUDY),marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
