"""Capture the same gain experiment with bounded whole-domain refinement."""

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("lfp-calorimetry-gain-v1")
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0,str(PREVIOUS))
import run_gain as first
from run_gain import claim, digest, encode, need, read


def bind():
    change = read(HERE / "protocol.json")
    original, *inputs, method = first.bind()
    attempt = first.RESULT.with_name("first-attempt.json")
    stopped = first.RESULT.with_name("termination.json")
    prior_pin = change["previous_freeze_sha256"]
    disposition = read(stopped)
    need(read(first.FREEZE) == method and digest(first.FREEZE) == prior_pin
         and read(attempt) == {"study":method["study"], "freeze_sha256":prior_pin}
         and disposition["freeze_sha256"] == prior_pin and disposition["exit_code"] == 130
         and not disposition["captured_study"] and not first.RESULT.exists(), "preserved interrupted gain attempt")
    paths = method["source_sha256"] | {str((PREVIOUS / name).relative_to(OWNER)): pin for name,pin in method["files_sha256"].items()}
    paths.update({str(p.relative_to(OWNER)):digest(p) for p in (first.FREEZE,attempt,stopped)})
    files = ("README.md", "protocol.json", "run_bounded_gain.py")
    freeze = {"study":change["study"], "source_sha256":paths, "files_sha256":{n:digest(HERE/n) for n in files}}
    return original | change, inputs, freeze


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh bounded calorimeter gain study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned calorimeter gain method")
    marker = {"study":method["study"], "freeze_sha256":args.freeze_sha256}
    attempt = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(attempt,marker)
        claim(RESULT,first.build(plan,*inputs,marker))
        print(digest(RESULT))
        return
    need(read(attempt) == marker and digest(RESULT) == args.study_sha256, "pinned calorimeter gain result")
    if args.action == "replay":
        need(encode(first.build(plan,*inputs,marker)) == RESULT.read_bytes(), "byte-identical bounded calorimeter gain replay")
        print(args.study_sha256)
    else:
        from audit_gain import audit
        sys.stdout.buffer.write(encode(audit(plan,*inputs,read(RESULT),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
