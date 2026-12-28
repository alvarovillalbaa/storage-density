"""Seal and replay the corrected independent frontier audit."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE))
from audit_frontier import audit
from run_frontier import bind, check_freeze, claim, digest, encode, need, read


METHOD = ("README.md", "protocol.json", "first-refusal.json", "check.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    original_plan = read(BASE / "protocol.json")
    base_pin = plan["base_freeze_sha256"]
    study_pin = plan["base_study_sha256"]
    source = BASE / "results/study.json"
    check_freeze(original_plan, base_pin)
    need(digest(source) == study_pin, "same frozen numerical capture")
    need(read(BASE / "results/first-attempt.json") ==
         {"study": original_plan["study"], "freeze_sha256": base_pin, "state": "exclusive_first_capture"},
         "same first capture")
    refusal = read(HERE / "first-refusal.json")
    need((refusal["original_freeze_sha256"], refusal["primary_study_sha256"]) == (base_pin, study_pin),
         "same refused audit context")
    manifest = {"study": plan["study"], "before_corrected_audit": True,
                "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    freeze = HERE / "freeze.json"
    if args.action == "seal":
        claim(freeze, manifest)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    need(digest(freeze) == pin and manifest == read(freeze), "pinned audit method")
    results = HERE / "results"
    marker = results / "first-attempt.json"
    first = {"study": plan["study"], "freeze_sha256": pin, "exclusive": True}
    if args.action == "capture":
        results.mkdir()
        claim(marker, first)
    else:
        need(marker.read_bytes() == encode(first), "same corrected attempt")
    corrected = original_plan | {"duration_s": [Q(h) for h in original_plan["duration_s"]]}
    result = audit(corrected, bind(original_plan), read(source))
    result |= {"study": plan["study"], "freeze_sha256": pin, "base_study_sha256": study_pin}
    file = results / "audit.json"
    if args.action == "capture":
        claim(file, result)
    else:
        need(file.read_bytes() == encode(result), "same corrected audit body")
    print(encode(result).decode(), end="")


if __name__ == "__main__":
    main()
