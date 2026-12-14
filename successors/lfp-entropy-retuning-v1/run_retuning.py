"""Seal and check a continuous quartic entropy retuning exclusion."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("lfp-quartic-entropy-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-quartic-entropy-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0,str(PREVIOUS))
import run_quartic_entropy as ancestor
from study import Interval as I, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["quartic_entropy_receipt_sha256"]
    proof = read(RECEIPT)
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"]
         and proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified quartic entropy study")
    paths = proof["files_sha256"] | {str(RECEIPT.relative_to(OWNER)):pin}
    for path,want in paths.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want,"confined exact input")
    old,ref,t0,fits,method = ancestor.bind()
    need(read(ancestor.FREEZE) == method and digest(ancestor.FREEZE) == proof["freeze_sha256"]
         and digest(ancestor.RESULT) == proof["study_sha256"],"same frozen predecessor")
    past = read(ancestor.RESULT)
    need(past["fits"]["quintic"]["exclusion"]["status"] == "excluded"
         and past["fits"]["quartic"]["exclusion"]["status"] == "excluded", "prior domain exclusions certified")
    named = ("README.md","protocol.json","run_retuning.py","tangent.py","audit_retuning.py")
    frozen = {"study":plan["study"], "source_sha256":paths, "files_sha256":{n:digest(HERE/n) for n in named}}
    return old | plan,ref,t0,fits["quintic"],frozen


def bridge_plan(plan):
    start = plan["li_poor_partition_x"]
    end,upper = plan["monotone_heating_screen"]["li_poor_x_domains"]["quintic"]
    lo,hi = plan["source"]["apex_composition"]["left"]
    need(Q(lo) < Q(start) < Q(end) < Q(upper) == Q(hi), "complete cover with prior upper exclusion")
    settings = plan["monotone_heating_screen"] | {"li_poor_x_domains":{"quintic":[start,end]},
                                                "cells_per_composition_axis":plan["upper_apex_exclusion_cells"]}
    return plan | {"monotone_heating_screen":settings}


def build(plan,ref,t0,fit,marker):
    from tangent import build_screen

    excess = ancestor.prior.cooling_polynomial(fit["coefficients"])
    excess[0] -= I(1)
    a,b,c,d = fit["contacts"]
    bridge = ancestor.exclusion(bridge_plan(plan),ref,t0,"quintic",excess,{"left":(a,b),"right":(c,d)})
    tangent = build_screen(plan,ref,t0,excess,fit)
    excluded = bridge["status"] == tangent["status"] == "excluded"
    return marker | {"upper_apex_bridge":bridge,"tangent_screen":tangent,
                     "status":"family_excluded" if excluded else "unresolved"}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(),"fresh entropy retuning study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned entropy retuning method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first,marker)
        claim(RESULT,build(*inputs,marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256,"pinned entropy retuning outcome")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == RESULT.read_bytes(),"byte-identical entropy retuning replay")
        print(digest(RESULT))
    else:
        from audit_retuning import audit
        sys.stdout.buffer.write(encode(audit(*inputs,bridge_plan(inputs[0]),read(RESULT),marker) | {"study_sha256":digest(RESULT)}))


if __name__ == "__main__":
    main()
