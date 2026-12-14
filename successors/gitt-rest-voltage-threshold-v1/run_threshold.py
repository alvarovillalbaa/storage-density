"""Freeze and replay the threshold and terminal-pulse control study."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ALIGNMENT = HERE.with_name("gitt-rest-voltage-alignment-v1")
sys.path.insert(0, str(ALIGNMENT))
import run_alignment as parent
from run_alignment import OWNER, claim, digest, encode, need, read
from threshold import measure

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
RECEIPT = OWNER / "docs/results/2026/11-27/gitt-rest-voltage-alignment-verification.json"
METHOD = ("README.md", "protocol.json", "threshold.py", "run_threshold.py",
          "audit_threshold.py", "tests/test_threshold.py")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["alignment_receipt_sha256"], "pinned alignment verification")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS", "accepted alignment verification")
    for file, pin in receipt["files_sha256"].items():
        need(digest(OWNER / file) == pin, f"unchanged alignment artifact {file}")
    previous, scope, _, pulse_set, pool, _, prev_freeze = parent.bind()
    need(previous["study"] == receipt["study"] and previous["model_roles"] == plan["model_roles"],
         "same alignment lineage and model roles")
    source = str((ALIGNMENT / "results/study.json").relative_to(OWNER))
    marker = parent.admit(prev_freeze, receipt["freeze_sha256"])
    prior = parent.recorded(marker, receipt["files_sha256"][source])
    need(not prior["unavailable_landmarks"] and prior["labels_minutes"] == scope["labels_minutes"],
         "complete alignment cohort")
    initial = prior["cases"]["joint_delays"][plan["initial_feasible_halfwidth_mV"]]
    need(all(initial[model]["status"] == "feasible" for model in plan["model_roles"]),
         "feasible initial halfwidth established in alignment")
    freeze = {"study": plan["study"], "before_first_threshold_capture": True,
              "alignment_receipt_sha256": plan["alignment_receipt_sha256"],
              "alignment_study_sha256": receipt["files_sha256"][source],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, previous, scope, pulse_set, pool, prior, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned threshold method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original threshold attempt")
    path = OUT / "study.json"
    need(digest(path) == pin, "externally pinned threshold outcome")
    return read(path)


def calculate(plan, previous, labels, prior, pin):
    samples = [row | {"voltage_mV": Q(row["voltage_mV"]),
                      "integrated_mAh": tuple(map(Q, row["integrated_mAh"]))}
               for row in prior["samples"]]
    terminal = plan["terminal_pulse"]
    need(all(sorted(row["pulse"] for row in samples if row["label_min"] == label and row["delay_s"] == delay)
             == list(range(1, terminal + 1)) for label in labels for delay in previous["delays_seconds"]),
         "complete paired terminal design")
    cohorts = {"all_landmarks": samples, "preterminal_control": [r for r in samples if r["pulse"] < terminal]}
    need(list(cohorts) == plan["cohorts"], "registered cohorts")
    rates = {"order_relaxation": None, "finite_droop": Q(previous["finite_maximum_droop_mV_per_mAh"])}
    cases = {}
    for name, readings in cohorts.items():
        cases[name] = {"landmarks": len(readings), "models": {
            model: measure(labels, readings, rates[model], plan) for model in plan["model_roles"]}}
    terminal_effect = {}
    for model in plan["model_roles"]:
        full = cases["all_landmarks"]["models"][model]["halfwidth_mV"]
        control = cases["preterminal_control"]["models"][model]["halfwidth_mV"]
        terminal_effect[model] = {"increase_mV": [max(0, full[0] - control[1]), full[1] - control[0]],
                                  "joint_addback_excluded_at_control_upper": full[0] > control[1]}
    return {"study": plan["study"], "freeze_sha256": pin, "labels_minutes": labels, "cohorts": cases,
            "terminal_landmarks": [r for r in prior["samples"] if r["pulse"] == terminal],
            "terminal_effect": terminal_effect}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, previous, scope, _, _, prior, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh threshold study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    outcome = calculate(plan, previous, scope["labels_minutes"], prior, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, outcome)
    else:
        need(path.read_bytes() == encode(outcome), "byte-identical threshold replay")
    print(digest(path))


if __name__ == "__main__":
    main()
