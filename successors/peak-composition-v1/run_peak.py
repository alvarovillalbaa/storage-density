"""Certify upper coexistence bounds with successively restricted composition."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PERIODIC = HERE.with_name("periodic-gradient-v1")
ELEMENTARY = HERE.with_name("global-energy-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/periodic-gradient-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PERIODIC))
from run_periodic import LOWER, OPEN, UNIFORM, claim, digest, encode, need, read
sys.path.insert(0, str(ELEMENTARY))
from bounds import log_bounds


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["periodic_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified periodic evidence")
    sources = receipt["files_sha256_from_research_root"].copy()
    sources[str(RECEIPT.relative_to(ROOT))] = pin
    sources[str((ELEMENTARY / "bounds.py").relative_to(ROOT))] = plan["elementary_bounds_sha256"]
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == expected, "confined verified dependency")
    study = PERIODIC / "results/study.json"
    need(digest(study) == receipt["study_sha256"] and
         read(study)["freeze_sha256"] == receipt["freeze_sha256"], "same audited periodic result")
    names = ("README.md", "protocol.json", "run_peak.py", "audit_peak.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, read(study), freeze


@lru_cache(maxsize=16384)
def entropy_support(m, p, grid):
    a, b = log_bounds(p / m), log_bounds((1 - p) / (1 - m))
    k = [2 * (p*x + (1-p)*y) / (p-m)**2 for x, y in zip(a, b, strict=True)]
    return Q((k[0]*grid).__floor__(), grid), Q(ceil(k[1]*grid), grid)


def peak_cut(m, old, b, h, pi, grid):
    left = ceil(3 * m * grid / 2) - 1
    right = ceil(old * grid) - 1

    def excludes(n):
        x = Q(n, grid)
        return 4*b*x**3 > 9*pi*pi*h*m*m*(x-m)

    if right <= left or not excludes(right):
        return None
    while right - left > 1:
        mid = (left + right) // 2
        if excludes(mid):
            right = mid
        else:
            left = mid
    return Q(right, grid)


def energy_certificate(m, w, b, plan):
    p = 1 - m
    precision = 10 ** plan["log_interval_decimal_places"]
    lattice = plan["peak_lattice_denominator"]
    pi = Q(plan["pi_upper"])
    stages = []
    for _ in range(plan["maximum_peak_cuts_per_proof"] + 1):
        k = entropy_support(m, p, precision)
        h = 2*w - k[0]
        deficit = max(Q(0), h-b)
        d = 1/(m*(1-m)) - k[1]
        diagonal_a, diagonal_b = d-2*deficit, 3*(b-deficit)
        determinant = diagonal_a*diagonal_b-4*deficit**2
        entry = {"entropy_probe": p, "coefficient": k}
        stages.append(entry)
        if b > h:
            return {"stiffness": b, "stages": stages, "terminal": "poincare", "margins": [b-h]}
        if min(diagonal_a, diagonal_b, determinant) > 0:
            return {"stiffness": b, "stages": stages, "terminal": "spectral",
                    "margins": [diagonal_a, diagonal_b, determinant]}
        peak = peak_cut(m, p, b, h, pi, lattice)
        if peak is None:
            return None
        entry["next_peak"] = peak
        p = peak
    return None


def refine(m, w, lo, hi, plan):
    best = None
    for _ in range(plan["upper_cut_search_steps"]):
        trial = (lo + hi) / 2
        proved = energy_certificate(m, w, trial, plan)
        if proved is None:
            lo = trial
        else:
            best, hi = proved, trial
    return best


def build(plan, parent, marker):
    pairs = {}
    views = {}
    for name, row in sorted(parent["views"].items()):
        m, w = Q(row["mean"]), Q(row["interaction"])
        lo, hi = map(Q, row["free_critical_interval"])
        cell = None
        if lo < hi:
            canonical = min(m, 1-m)
            cell = f"{w}:{canonical}"
            if cell not in pairs:
                proof = refine(canonical, w, lo, hi, plan)
                pairs[cell] = {"lower_mean": canonical, "interaction": w, "parent_upper": hi, "proof": proof}
            pair = pairs[cell]
            need(pair["parent_upper"] == hi, "shared complementary bracket")
            if pair["proof"] is not None:
                hi = pair["proof"]["stiffness"]
        views[name] = {"pair": cell, "free_critical_interval": [lo, hi], "periodic_critical_interval": [lo/4, hi/4]}

    grid = []
    counts = Counter()
    for row in parent["grid"]:
        stiffness = Q(row["b"])
        view = views[row["view_id"]]
        item = {"case_id": row["case_id"], "view_id": row["view_id"], "b": stiffness}
        for boundary in ("free", "periodic"):
            was = row[f"{boundary}_verdict"]
            top = view[f"{boundary}_critical_interval"][1]
            cell = view["pair"]
            tighter = cell is not None and pairs[cell]["proof"] is not None
            now = UNIFORM if was == OPEN and tighter and stiffness >= top else was
            need(was != LOWER or not tighter or stiffness < top, "known competitor cannot meet new unique-uniform bound")
            item[f"{boundary}_verdict"] = now
            counts[f"{boundary}:{now}"] += 1
            counts[f"{boundary}:new_uniform"] += now != was
        grid.append(item)
    return marker | {"counts": dict(counts), "views": views, "proofs_by_pair": pairs, "grid": grid}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, parent, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh peak-composition study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == freeze and digest(FREEZE) == args.freeze_sha256, "pinned peak-composition method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256,
              "parent_study_sha256": digest(PERIODIC / "results/study.json")}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(plan, parent, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned peak-composition outcome")
    if args.action == "replay":
        need(study.read_bytes() == encode(build(plan, parent, marker)), "byte-identical peak-composition replay")
        print(args.study_sha256)
    else:
        from audit_peak import audit
        sys.stdout.buffer.write(encode(audit(plan, parent, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
