"""Certify continuum coexistence upper bounds bin by bin in composition."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import ceil, isqrt, lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PEAK = HERE.with_name("peak-composition-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/peak-composition-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PEAK))
from run_peak import LOWER, OPEN, UNIFORM, claim, digest, encode, entropy_support, log_bounds, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["peak_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified peak evidence")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == expected, "confined verified dependency")
    parent = PEAK / "results/study.json"
    saved = read(parent)
    need(digest(parent) == receipt["study_sha256"] and saved["freeze_sha256"] == receipt["freeze_sha256"],
         "same audited peak result")
    names = ("README.md", "protocol.json", "run_path.py", "audit_path.py")
    method = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, saved, method


def lattice(m, plan):
    n = plan["regular_lattice_denominator"]
    denominator = lcm(n, 2 ** plan["dyadic_endpoint_refinement"], m.denominator)
    edge = {denominator // (2**j) for j in range(1, plan["dyadic_endpoint_refinement"] + 1)}
    points = set(range(0, denominator + 1, denominator // n)) | edge | {denominator-x for x in edge}
    mean = int(denominator*m)
    return denominator, sorted(points | {mean}), mean


@lru_cache(maxsize=4096)
def potential(x, w):
    a, d = log_bounds(x), log_bounds(1-x)
    bulk = [x*u + (1-x)*v + w*x*(1-x) for u, v in zip(a, d, strict=True)]
    slope = log_bounds(x/(1-x))
    return bulk, [s+w*(1-2*x) for s in slope]


def cell_edges(points, denominator, m, w, scale):
    mean_hi = potential(m, w)[0][1]
    edges = []
    for u, v in pairwise(points):
        mid, radius = Q(u+v, 2*denominator), Q(v-u, 2*denominator)
        f, slope = potential(mid, w)
        floor = f[0] - mean_hi - (w-2)*radius**2
        edges.append(((scale*(floor-slope[1]*radius)).__floor__(),
                      (scale*(floor+slope[0]*radius)).__floor__()))
    return edges


def certify_pair(m, w, plan):
    scale, stiffness = plan["lower_potential_units"], plan["stiffness_units"]
    pi = Q(plan["pi_upper"])
    den, points, mean = lattice(m, plan)
    first = points.index(mean)
    bounds = []
    for u, v in pairwise(points[first:]):
        p, q = Q(u, den), Q(v, den)
        coefficient = entropy_support(m, min(q, 1-m), scale)[0]
        h = max(0, 2*w-coefficient)
        factor, name = Q(1), "poincare"
        if p >= 3*m/2:
            ratio_factor = 9*pi*pi*m*m*(p-m)/(4*p**3)
            if ratio_factor < factor:
                factor, name = ratio_factor, "gradient_variance"
        bounds.append({"upper_ticks": (h*factor*stiffness).__floor__()+1, "certificate": name})

    edges = cell_edges(points, den, m, w, scale)
    widths = [v-u for u, v in pairwise(points)]
    constant = pi*pi*stiffness*den**2/2
    steps = plan["slope_denominator"] * den
    for t in range(plan["slope_min_ticks"], plan["slope_max_ticks"]+1):
        line = [ceil(Q(t*(x-mean)*scale, steps)) for x in points]
        cells = [min(a-u, b-v) for (a, b), u, v in zip(edges, line[:-1], line[1:], strict=True)]
        offset = max(0, -min(cells[:first]))
        area = 0
        for i in range(first, len(cells)):
            if cells[i] < -offset:
                offset = -cells[i]
                area = sum(widths[j]*isqrt((cells[j]+offset)*scale) for j in range(first, i))
            if area:
                limit = (constant*Q(offset, area)**2).__floor__()+1
                if limit < bounds[i-first]["upper_ticks"]:
                    bounds[i-first] = {"upper_ticks": limit, "certificate": "affine_potential", "slope_ticks": t}
            area += widths[i]*isqrt((cells[i]+offset)*scale)

    return {"composition_ticks": points[first:], "composition_denominator": den, "bins": bounds,
            "sufficient_stiffness": Q(max(x["upper_ticks"] for x in bounds), stiffness)}


def build(plan, parent, marker):
    pairs, views, grid = {}, {}, []
    counts = Counter()
    for key, row in parent["proofs_by_pair"].items():
        m, w = Q(row["lower_mean"]), Q(row["interaction"])
        pairs[key] = certify_pair(m, w, plan)
        counts.update(x["certificate"] for x in pairs[key]["bins"])
    for key, row in parent["views"].items():
        pair = row["pair"]
        lo, hi = map(Q, row["free_critical_interval"])
        if pair is not None:
            sufficient = pairs[pair]["sufficient_stiffness"]
            need(lo < sufficient, "known competitor below the independently derived upper")
            hi = min(hi, sufficient)
        views[key] = {"pair": pair, "free_critical_interval": [lo, hi], "periodic_critical_interval": [lo/4, hi/4]}
    for row in parent["grid"]:
        key, b = row["view_id"], Q(row["b"])
        next_row = row.copy()
        for boundary in ("free", "periodic"):
            field = f"{boundary}_verdict"
            old = row[field]
            hi = views[key][f"{boundary}_critical_interval"][1]
            prior = Q(parent["views"][key][f"{boundary}_critical_interval"][1])
            tighter = hi < prior
            need(old != LOWER or not tighter or b < hi, "known grid competitor below new upper")
            if tighter and b >= hi and old == OPEN:
                next_row[field] = UNIFORM
                counts[f"{boundary}:new_uniform"] += 1
            counts[f"{boundary}:{next_row[field]}"] += 1
        grid.append(next_row)
    need(len(pairs) == plan["expected_complementary_pairs"] and len(views) == plan["expected_views"] and
         len(grid) == plan["expected_grid_rows"], "complete predecessor roles")
    return marker | {"pairs": pairs, "views": views, "grid": grid, "counts": dict(counts)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, parent, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh composition path study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned composition path method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256,
              "parent_study_sha256": digest(PEAK / "results/study.json")}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(plan, parent, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned composition path outcome")
    if args.action == "replay":
        need(study.read_bytes() == encode(build(plan, parent, marker)), "byte-identical composition path replay")
        print(args.study_sha256)
    else:
        from audit_path import audit
        sys.stdout.buffer.write(encode(audit(plan, parent, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
