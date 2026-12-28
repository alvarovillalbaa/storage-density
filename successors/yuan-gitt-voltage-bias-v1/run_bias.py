"""Seal and replay an offset sensitivity on accepted campaign knots."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-campaign-transfer-v1")
sys.path.insert(0, str(HERE.with_name("yuan-gitt-rest-delay-v1")))
sys.path.insert(0, str(PARENT))
from run_rest import claim, digest, encode, need, read

RECEIPT = OWNER / "docs/results/2026/11-27/yuan-gitt-campaign-transfer-verification.json"
METHOD = ("README.md", "protocol.json", "alignment.py", "run_bias.py", "audit_bias.py", "tests/test_alignment.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["campaign_receipt_sha256"], "pinned campaign receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(
        digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()), "unchanged campaign evidence")
    marker = read(PARENT / "freeze.json")
    need(all(digest(PARENT / p) == h for p, h in marker["files_sha256"].items()), "unchanged campaign method")
    earlier = read(PARENT / "results/study.json")
    need(earlier["freeze_sha256"] == receipt["freeze_sha256"] == digest(PARENT / "freeze.json")
         and earlier["archive_sha256"] == receipt["source"]["archive_sha256"]
         and read(PARENT / "protocol.json")["shared_delay_s"] == plan["matched_delay_s"],
         "accepted campaign and 30-minute measurement")
    freeze = {
        "study": plan["study"], "campaign_receipt_sha256": plan["campaign_receipt_sha256"],
        "campaign_study_sha256": digest(PARENT / "results/study.json"),
        "files_sha256": {p: digest(HERE / p) for p in METHOD},
    }
    return plan, earlier, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned offset protocol")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original offset study capture")
    path = OUT / "study.json"
    need(digest(path) == pin, "externally pinned offset study result")
    return read(path)


def numeric_knots(rows):
    return [{**r, "q_mAh": Q(r["q_mAh"]), "v30_mV": Q(r["v30_mV"])} for r in rows]


def evaluate(plan, earlier, pin):
    from alignment import fit

    pairs = {}
    for label, pair in earlier["pairs"].items():
        branches, radii = [], {}
        for direction, sign in plan["directions"].items():
            parent = pair["comparisons"][direction]["common_translation"]
            short, long = (numeric_knots(pair[arm]["curves"][direction]) for arm in ("short", "long"))
            radius = min(short[0]["q_mAh"], long[0]["q_mAh"])
            selected = [r for r in short if long[0]["q_mAh"] + radius <= r["q_mAh"] <= long[-1]["q_mAh"] - radius]
            need(radius > 0 and radius == Q(parent["radius_mAh"]) and selected
                 and [r["pulse_step"] for r in selected] == [r["pulse_step"] for r in parent["points"]],
                 "same uniformly supported knots as the campaign comparison")
            branches.append((direction, sign, selected, long))
            radii[direction] = radius
        radius = min(radii.values())
        pairs[label] = {
            "type": Path(pair["short"]["member"]).stem.rsplit("_", 1)[1],
            "joint_charge_zero_bias": fit(branches, radius, False),
            "joint_charge_free_bias": fit(branches, radius, True),
            "separate_charge_free_bias": {b[0]: fit([b], radii[b[0]], True) for b in branches},
        }
    need(sum(p["joint_charge_free_bias"]["knots"] for p in pairs.values()) == 168, "complete comparison cohort")
    return {"study": plan["study"], "freeze_sha256": pin, "band_mV": plan["comparison_band_mV"], "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, earlier, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh offset study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = evaluate(plan, earlier, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical offset study")
    print(digest(path))


if __name__ == "__main__":
    main()
