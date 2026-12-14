"""Freeze and replay the sharp lower paired-work study."""

import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
UPPER = HERE.with_name("stanford-bypass-work-v1")
RECEIPT = OWNER / "docs/results/2026/11-26/stanford-bypass-work-verification.json"
FILES = ("README.md", "protocol.json", "minimum.py", "run_minimum.py", "audit_minimum.py", "tests/test_minimum.py")

sys.path.insert(0, str(UPPER))
import run_work as parent
from run_work import check, digest, read, row_id, settings
sys.path.pop(0)


def bind(plan):
    check(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned sharp upper work receipt")
    receipt = read(RECEIPT)
    check(receipt["status"] == "PASS" and receipt["source"]["dataset_doi"] == plan["dataset_doi"], "same Stanford archive")
    for name, pin in receipt["files_sha256"].items():
        check(digest(OWNER / name) == pin, f"unchanged sharp upper work result {name}")
    design = read(UPPER / "protocol.json")
    parent.frozen(design, receipt["files_sha256"][f"successors/{UPPER.name}/freeze.json"])
    series, chain, guarded, sign = parent.bind(design)
    return design, series, chain, guarded, sign, read(UPPER / "results/study.json")


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def summarize(rows, design):
    results = {}
    for w, f, d in settings(design):
        arms = [r["by_bias_V"][w][f][d] for r in rows]
        lows = [a["infimum_Wh"] for a in arms]
        old = [a["prior_lower_Wh"] for a in arms]
        gains = [x - y for x, y in zip(lows, old, strict=True)]
        results.setdefault(w, {}).setdefault(f, {})[d] = {"mean_infimum_Wh": sum(lows) / len(arms),
            "mean_prior_lower_Wh": sum(old) / len(arms), "mean_tightening_Wh": sum(gains) / len(arms),
            "positive_margin": sum(x > 0 for x in lows), "unattained": sum(not a["attained"] for a in arms),
            "tightened": sum(x > 0 for x in gains)}
    return results


def analyze(plan, source, pin):
    from voltage_profile import Profile
    from minimum import lower_arms

    design, series, chain, guarded, sign, upper = source
    chain_source, original, _ = chain.bind(read(series.PARENT / "protocol.json"))
    curves, _ = chain.profiles(chain_source, original)
    cutoff = Q(design["cell_floor_V"])
    result = []
    for row, mid, high in zip(guarded["cases"], sign["cases"], upper["cases"], strict=True):
        model, ambient, rate = row_id(row)
        check((model, ambient, rate) == row_id(mid) == row_id(high), "same three inherited case rosters")
        cells = {k: curves[model, k][ambient, rate] for k in range(1, 7)}
        late = {k: c.crossing(cutoff)[1] for k, c in cells.items()}
        labels = {(Q(w), Q(f), Q(d)): high["by_bias_V"][w][f][d]["headroom_label"] for w, f, d in settings(design)}
        bounds = lower_arms(cells, Profile, late, cutoff, labels)
        arms = {}
        for w, f, d in settings(design):
            best = bounds[Q(w), Q(f), Q(d)]
            before = row["by_error_V"][w]["arms"][f][d]
            top = high["by_bias_V"][w][f][d]
            floor = Q(before["paired_gain_Wh"][0])
            corner = min(Q(before[k]) for k in ("early_corner_gain_Wh", "late_corner_gain_Wh"))
            maximum = Q(top["supremum_Wh"])
            label = mid["by_bias_V"][w]["drops_V"][d]["floors_V"][f]["label"]
            check(label == top["headroom_label"] and 0 <= floor <= best["infimum_Wh"] <= corner <= maximum,
                  "sharp lower bound within earlier enclosure and observed corners")
            check(Q(w) or (best["attained"] and best["infimum_Wh"] == maximum), "matched zero-error interval")
            arms.setdefault(w, {}).setdefault(f, {})[d] = {**best, "prior_lower_Wh": floor,
                "best_lower_corner_Wh": corner, "supremum_Wh": maximum, "headroom_label": label}
        result.append({"model": model, "ambient_C": ambient, "rate_C": rate, "by_bias_V": arms})
    check(len(result) == 12, "complete model and condition roster")
    return {"study": plan["version"], "freeze_sha256": pin, "cases": result, "summary": summarize(result, design)}


def manifest(plan):
    return {"study": plan["version"], "before_first_lower_work_results": True,
            "files_sha256": {name: digest(HERE / name) for name in FILES}}


def frozen(plan, pin):
    path = HERE / "freeze.json"
    check(pin == digest(path) and read(path) == manifest(plan), "external pin and unchanged lower work method")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    source = bind(plan)

    def save(path, value):
        blob = encode(value)
        if args.action == "replay":
            check(path.read_bytes() == blob, f"exact replay {path.name}")
        else:
            with path.open("xb") as handle:
                handle.write(blob)

    if args.action == "freeze":
        save(HERE / "freeze.json", manifest(plan))
        print(digest(HERE / "freeze.json"))
        return
    pin = args.freeze_sha256
    frozen(plan, pin)
    output = HERE / "results"
    if args.action == "capture":
        output.mkdir()
    save(output / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    save(output / "study.json", analyze(plan, source, pin))
    print(json.dumps({"status": "PASS", "study_sha256": digest(output / "study.json")}))


if __name__ == "__main__":
    main()
