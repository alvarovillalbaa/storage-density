"""Reproduce the composition result and apply the corrected independent proof."""

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-calorimetry-composition-bias-v1.0.1")
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_corrected as parent
from run_corrected import claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    inputs, before, inherited = parent.bind()
    pin = plan["audit_correction_freeze_sha256"]
    need(digest(parent.FREEZE) == pin and read(parent.FREEZE) == inherited, "same frozen audit correction")
    sources = inherited["source_sha256"] | {
        str((PARENT / name).relative_to(OWNER)): sha for name, sha in inherited["files_sha256"].items()
    }
    sources[str(parent.FREEZE.relative_to(OWNER))] = pin
    own = ("README.md", "protocol.json", "run_verified.py")
    return inputs, before, {"study": plan["study"], "source_sha256": sources,
                            "files_sha256": {name: digest(HERE / name) for name in own}}


def reproduce(inputs, before, marker):
    result = parent.original.build(*inputs, marker)
    need(encode(result) == encode(before | marker), "original scientific content reproduced")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs, before, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh composition verification")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned composition method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    attempt = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(attempt, marker)
        claim(RESULT, reproduce(inputs, before, marker))
        print(digest(RESULT))
        return
    need(read(attempt) == marker and digest(RESULT) == args.study_sha256, "pinned composition result")
    if args.action == "replay":
        need(encode(reproduce(inputs, before, marker)) == RESULT.read_bytes(), "byte-identical composition replay")
        print(args.study_sha256)
    else:
        proof = parent.corrected(inputs, read(RESULT), marker) | {"study_sha256": args.study_sha256}
        sys.stdout.buffer.write(encode(proof))


if __name__ == "__main__":
    main()
