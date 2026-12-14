"""Certify explicit finite-witness bounds at the remaining coexistence targets."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("optimized-composition-offset-v1")
PROPOSALS = HERE.with_name("coexistence-brackets-v1") / "proposals.json"
RECEIPT = OWNER / "docs/results/2026/12-03/optimized-composition-offset-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_offset as prior
from run_offset import LOWER, OPEN, UNIFORM, claim, digest, encode, need, read
from bounds import log_bounds, pi_bounds
from relax import optimize, seeds


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["parent_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["status"] ==
         receipt["independent_audit"]["status"] == "PASS","accepted preceding grid")
    paths = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,want in paths.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,"confined verified dependency")
    _,_,_,peak,full_span,method = prior.bind()
    result = read(prior.STUDY)
    need(read(prior.FREEZE) == method and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and digest(prior.STUDY) == receipt["study_sha256"] and result["freeze_sha256"] == receipt["freeze_sha256"],
         "same audited predecessor result")
    need(str(PROPOSALS.relative_to(ROOT)) in paths,"pinned starting profiles")
    files = ("README.md","protocol.json","relax.py","run_witness.py","audit_witness.py")
    marker = {"study":plan["study"],"source_sha256":paths,"files_sha256":{n:digest(HERE/n) for n in files}}
    return plan,peak,full_span,result,read(PROPOSALS)["profiles"],marker


def enclosure(interval, units):
    a,b = interval
    return Q(floor(a*units),units),Q(ceil(b*units),units)


def log_term(x, coefficient, units):
    if not x:
        return Q(0),Q(0)
    interval = enclosure(log_bounds(x),units**2)
    lo,hi = interval if coefficient >= 0 else interval[::-1]
    return coefficient*lo, coefficient*hi


def bulk(w,x,units):
    energy = w*x*(1-x)
    return tuple(a+b+energy for a,b in zip(log_term(x,x,units),log_term(1-x,1-x,units),strict=True))


def primitive(w,x,units):
    polynomial = (1-2*x)/4+w*x*x*(3-2*x)/6
    return tuple(a+b+polynomial for a,b in
                 zip(log_term(x,x*x/2,units),log_term(1-x,-(1-x)**2/2,units),strict=True))


def certify(w,m,b,knots,units):
    need(knots[0][0] == 0 and knots[-1][0] == 1 and all(0 <= c <= 1 for _,c in knots),"admissible coordinates")
    grouped = list(pairwise(knots))
    need(all(x<y for (x,_),(y,_) in grouped),"strict spatial order")
    need(sum((y-x)*(p+q)/2 for (x,p),(y,q) in grouped) == m,"exact fixed inventory")
    J = sum((q-p)**2/(y-x) for (x,p),(y,q) in grouped)
    need(J > 0,"nonconstant field")
    energy = [Q(0),Q(0)]
    for (x,p),(y,q) in grouped:
        lo,hi = sorted((p,q))
        if lo == hi:
            low,high = bulk(w,lo,units)
        else:
            large,small = primitive(w,hi,units),primitive(w,lo,units)
            low,high = (large[0]-small[1])/(hi-lo),(large[1]-small[0])/(hi-lo)
        energy[0] += (y-x)*low
        energy[1] += (y-x)*high
    lo,hi = bulk(w,m,units)
    D = energy[0]-hi,energy[1]-lo
    pl,ph = pi_bounds()
    target = D[0]+b*J/(2*ph**2),D[1]+b*J/(2*pl**2)
    zero = enclosure((-2*pl**2*D[1]/J,-2*ph**2*D[0]/J),units) if D[1]<0 else None
    return {"knots":knots,"derivative_integral":J,"bulk_excess_interval":enclosure(D,units),
            "target_excess_interval":enclosure(target,units),"zero_stiffness_interval":zero}


def build(plan,peak,full_span,previous,proposals,marker):
    outstanding = [row for row in previous["targets"] if row["status"] == "unresolved"]
    need(len(outstanding) == plan["expected_canonical_targets"]
         and sum(len(r["roles"]) for r in outstanding) == plan["expected_open_grid_cases"],"all remaining cases")
    rows_by_id = {row["case_id"]:row for row in previous["grid"]}
    units = plan["outward_energy_units"]
    stiffness_units = plan["strict_stiffness_units"]
    rows,lower = [],{}
    for card in outstanding:
        pair,b = card["pair"],Q(card["free_equivalent_stiffness"])
        view_ids = {rows_by_id[case]["view_id"] for case,_ in card["roles"]}
        canonical, = view_ids & proposals.keys()
        w,m = (Q(peak["proofs_by_pair"][pair][k]) for k in ("interaction","lower_mean"))
        inherited = [tuple(map(Q,k)) for k in proposals[canonical]["knots"]]
        earlier,upper = map(Q,full_span["views"][canonical]["free_critical_interval"])
        attempts = []
        for label,seed in seeds(plan,float(w),m,inherited):
            field,steps = optimize(plan,float(w),m,b,seed)
            proof = certify(w,m,b,field,units)
            attempts.append({"seed":label,"accepted_steps":steps,**proof})
        candidates = [(proof["zero_stiffness_interval"][0],i) for i,proof in enumerate(attempts)
                      if proof["zero_stiffness_interval"] is not None]
        best,index = max(candidates,default=(Q(0),None))
        chosen = max(earlier,Q(ceil(best*stiffness_units)-1,stiffness_units))
        need(chosen < upper,"retained all-profile upper bound")
        status = "lower_energy_field" if chosen >= b else "unresolved"
        lower[pair] = chosen
        rows.append({"pair":pair,"roles":card["roles"],"free_equivalent_stiffness":b,"status":status,
                     "inherited_lower":earlier,"certified_lower":chosen,"selected_attempt":index,"attempts":attempts})
    grid = []
    for old in previous["grid"]:
        row = old.copy()
        pair = full_span["views"][row["view_id"]]["pair"]
        if pair in lower:
            for mode,factor in (("free",1),("periodic",4)):
                tag = f"{mode}_verdict"
                if factor*Q(row["b"]) <= lower[pair]:
                    need(row[tag] != UNIFORM,"explicit lower-energy field respects the uniform certificates")
                    row[tag] = LOWER
        grid.append(row)
    return marker | {"targets":rows,"certified_free_lower_by_pair":lower,"grid":grid}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(),"fresh finite-witness study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned finite-witness method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256,"parent_study_sha256":digest(prior.STUDY)}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,build(*inputs,marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256,"pinned finite-witness result")
    if args.action == "replay":
        need(STUDY.read_bytes() == encode(build(*inputs,marker)),"byte-identical finite-witness replay")
        print(args.study_sha256)
    else:
        from audit_witness import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(STUDY),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
