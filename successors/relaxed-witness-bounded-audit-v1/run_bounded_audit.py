"""Verify the frozen finite witnesses with outward-rounded audit logarithms."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.with_name("relaxed-composition-witness-v1")
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_witness as original
import audit_witness as independent
from audit_peak import ln
from run_witness import claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    *inputs, parent = original.bind()
    freeze_pin,study_pin = (plan[k] for k in ("parent_freeze_sha256","parent_study_sha256"))
    need(read(original.FREEZE) == parent and digest(original.FREEZE) == freeze_pin
         and digest(original.STUDY) == study_pin,"same captured profiles and proof")
    result = read(original.STUDY)
    first = original.STUDY.with_name("first-attempt.json")
    marker = read(first)
    need(marker["freeze_sha256"] == freeze_pin and all(result[k] == v for k,v in marker.items()),
         "same retained first outcome")
    files = ("README.md","protocol.json","run_bounded_audit.py")
    sources = parent["source_sha256"] | {str((PARENT/n).relative_to(ROOT)):h for n,h in parent["files_sha256"].items()}
    sources |= {str(original.FREEZE.relative_to(ROOT)):freeze_pin,str(original.STUDY.relative_to(ROOT)):study_pin,
                str(first.relative_to(ROOT)):digest(first)}
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{n:digest(HERE/n) for n in files}}
    return plan,inputs,result,marker,freeze


def evaluate(plan, inputs, result, marker):
    units = 10**plan["outward_log_places"]

    @lru_cache(maxsize=4096)
    def bounded(x):
        a,b = ln(x)
        return Q((a*units).__floor__(),units),Q((b*units).__ceil__(),units)

    independent.ln = bounded
    return independent.audit(*inputs,result,marker)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,inputs,result,old_marker,method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(),"fresh bounded audit")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned bounded audit method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256,
              "parent_study_sha256":plan["parent_study_sha256"]}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,marker | evaluate(plan,inputs,result,old_marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256,"pinned bounded audit result")
    if args.action == "replay":
        need(original.STUDY.read_bytes() == encode(original.build(*inputs,old_marker)),"identical original scientific replay")
        print(args.study_sha256)
    else:
        audit = evaluate(plan,inputs,result,old_marker)
        need(read(STUDY) == marker | audit,"reproduced bounded independent audit")
        sys.stdout.buffer.write(encode(audit | {"study_sha256":args.study_sha256,
                                               "scientific_capture_sha256":plan["parent_study_sha256"]}))


if __name__ == "__main__":
    main()
