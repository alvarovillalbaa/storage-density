"""Revisit the last open grid cases with a refined all-profile bound."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("relaxed-witness-bounded-audit-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/relaxed-composition-witness-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_bounded_audit as parent
from run_witness import LOWER, OPEN, UNIFORM, claim, digest, encode, need, read
from dual import complete, mesh, search


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["parent_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["status"] ==
         receipt["independent_audit"]["status"] == "PASS","accepted witness and independent audit")
    paths = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,want in paths.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,"confined verified dependency")
    _,inputs,witness,_,bound_freeze = parent.bind()
    need(read(parent.FREEZE) == bound_freeze and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(parent.STUDY) == receipt["study_sha256"],"same bounded audit")
    _,peak,span,offset,_ = inputs
    _,_,geometry,_,_,_ = parent.original.prior.bind()
    files = ("README.md","protocol.json","dual.py","run_dual.py","audit_dual.py")
    freeze = {"study":plan["study"],"source_sha256":paths,"files_sha256":{n:digest(HERE/n) for n in files}}
    return plan,geometry,peak,span,offset,witness,freeze


def work_roots(plan,geometry,coarse,old,b,base):
    reused = {(i,j) for r in old["attempted_boxes"] if r["proof"]["status"] == "certified"
              for i,j in [r["root_indices"]]} if b >= base else set()
    attempted = []
    for i,strip in enumerate(coarse["split_bins"]):
        for j,(row,control) in enumerate(zip(strip,coarse["one_sided_bins"],strict=True)):
            tick = min(row[0],control[0])
            if Q(tick,geometry["stiffness_units"]) <= b or (i,j) in reused:
                continue
            hint = None if row[1] is None else round(Q(row[1]*plan["slope_units"],geometry["slope_denominator"]))
            attempted.append((tick,i,j,hint))
    return [(i,j,hint) for _,i,j,hint in sorted(attempted,key=lambda r:(-r[0],r[1],r[2]))]


def build(plan,geometry,peak,span,offset,witness,marker):
    records,upper = [],{}
    open_cases = [row for row in witness["targets"] if row["status"] == "unresolved"]
    need(len(open_cases) == plan["expected_canonical_targets"]
         and sum(len(r["roles"]) for r in open_cases) == plan["expected_open_grid_cases"],"all remaining cases")
    for row in open_cases:
        pair,base = row["pair"],Q(row["free_equivalent_stiffness"])
        w,m = (Q(peak["proofs_by_pair"][pair][k]) for k in ("interaction","lower_mean"))
        inherited, = (c for c in offset["targets"] if c["pair"] == pair and Q(c["free_equivalent_stiffness"]) == base)
        hi = Q(next(v["free_critical_interval"][1] for v in span["views"].values() if v["pair"] == pair))
        coarse = span["pairs"][pair]
        outline = mesh(plan,geometry,coarse)
        levels = (base,base+(hi-base)*Q(plan["fallback_upper_fraction"]))
        attempts = []
        for b in levels:
            roots = work_roots(plan,geometry,coarse,inherited,b,base)
            attempted = search(plan,w,m,b,outline,roots,geometry["lower_potential_units"],Q(geometry["pi_upper"]))
            certified = len(attempted)==len(roots) and all(complete(r["tree"]) for r in attempted)
            attempts.append({"stiffness":b,"status":"certified" if certified else "open",
                             "required_roots":len(roots),"attempted_boxes":attempted})
            if certified:
                need(Q(row["certified_lower"]) < b < hi,"improved upper above retained witness")
                upper[pair] = b
                break
        records.append({"pair":pair,"roles":row["roles"],"attempts":attempts})
    grid = []
    for origin in witness["grid"]:
        row = origin.copy()
        pair = span["views"][row["view_id"]]["pair"]
        if pair in upper:
            for mode,factor in (("free",1),("periodic",4)):
                tag = f"{mode}_verdict"
                if factor*Q(row["b"]) >= upper[pair]:
                    need(row[tag] != LOWER,"no conflict with a competing profile")
                    row[tag] = UNIFORM
        grid.append(row)
    return marker | {"targets":records,"certified_free_upper_by_pair":upper,"grid":grid}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(),"fresh continuous dual study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned continuous dual method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256,
              "parent_study_sha256":digest(parent.original.STUDY)}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,build(*inputs,marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256,"pinned continuous dual outcome")
    if args.action == "replay":
        need(STUDY.read_bytes() == encode(build(*inputs,marker)),"byte-identical continuous dual replay")
        print(args.study_sha256)
    else:
        from audit_dual import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(STUDY),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
