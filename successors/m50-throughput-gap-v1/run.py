"""Capture or replay the paired throughput decomposition of LG M50 work."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

from work import additional, aligned, curve, window


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / "m50-energy-recovery-v1"
SOURCE = HERE.parent / "m50-lab-transfer-v1"
RECEIPT = OWNER / "docs/results/2026/11-25/m50-energy-recovery-verification.json"
FROZEN = ("README.md", "protocol.json", "run.py", "work.py", "tests/test_work.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2, default=str) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_frozen(folder, expected):
    freeze = folder / "freeze.json"
    require(digest(freeze) == expected, f"accepted parent freeze {folder.name}")
    for name, value in load(freeze)["files_sha256"].items():
        require(digest(folder / name) == value, f"pinned {folder.name}/{name}")


def upstream(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "accepted recovery receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS", "accepted recovery evidence")
    check_frozen(PARENT, receipt["freeze"]["sha256"])
    check_frozen(SOURCE, receipt["sources"]["parent_freeze_sha256"])
    prior = OWNER / receipt["result"]["path"]
    require(digest(prior) == receipt["result"]["sha256"], "accepted full-energy ledgers")
    return load(PARENT / "protocol.json"), load(prior), load(SOURCE / "source-manifest.json")


def certify(segments, rows, parent, clock_limit, expected, integrate):
    total = segments[-1].hi
    whole, bound = window(segments, Q(0), total)
    correction = sum(s.correction for s in segments)
    reference = integrate(rows, "test_s", clock_limit)
    require(reference["Ah"] == total == Q(expected["Ah"])
            and reference["Wh"] == whole + correction == Q(expected["Wh"])
            and len(segments) == reference["intervals"] == expected["intervals"],
            f"exact parent charge and work reconciliation for {parent}")
    elapsed = rows[-1].test_s - rows[0].test_s
    return {"Ah": total, "Wh": reference["Wh"], "charge_linear_Wh": whole,
            "signed_correction_Wh": correction, "interpolation_bound_Wh": bound,
            "average_current_A": total * 3600 / elapsed, "intervals": len(segments)}


def analyze(plan, pin, upstream_protocol, accepted, source):
    sys.path.insert(0, str(PARENT))
    try:
        reader = runpy.run_path(str(PARENT / "run.py"))
    finally:
        sys.path.pop(0)
    header = runpy.run_path(str(SOURCE / "chen.py"))["HEADER"]
    fractions = [Q(x) for x in plan["throughput_fractions"]]
    require(fractions == [Q(i, 5) for i in range(6)], "registered five equal bands")
    ledger = {(row["cell"], row["discharge_step"]): row for row in accepted["cycles"]}
    dt_limit = Q(upstream_protocol["metrology"]["maximum_active_interval_s"])
    cycles, contrasts = [], []
    for spec in source["files"]:
        cell = Path(spec["filename"]).stem.removeprefix("LGM50_cell")
        stages = reader["records"](spec, header)
        compared = {}
        for pair in upstream_protocol["pairs"]:
            step = pair["discharge_step"]
            prior = ledger[cell, step]
            current = Q(pair["current_A"])
            require(current == Q(prior["current_A"]), "same rated current")
            original_dis = stages[step]
            dis = curve(original_dis, reverse=True)
            dis_meter = certify(dis, original_dis, "discharge", dt_limit, prior["discharge"], reader["integrate"])
            row = {"cell": cell, "current_A": current, "status": prior["status"], "discharge": dis_meter}
            charge_steps = pair["following_charge_steps"]
            if charge_steps:
                require(prior["status"] == "return_observed", "preserve archived complete return")
                original_chg = stages[charge_steps[0]] + stages[charge_steps[1]]
                chg = curve(original_chg)
                chg_meter = certify(chg, original_chg, "recharge", dt_limit, prior["charge"], reader["integrate"])
                cases = {end: aligned(chg, dis, end, fractions) for end in ("bottom", "top")}
                actual_gap = chg_meter["Wh"] - dis_meter["Wh"]
                chord_gap = chg_meter["charge_linear_Wh"] - dis_meter["charge_linear_Wh"]
                for case in cases.values():
                    require(case["shared_gap_Wh"] + case["unmatched_gap_Wh"] == chord_gap
                            and abs(actual_gap - chord_gap)
                            <= case["shared_bound_Wh"] + case["unmatched_bound_Wh"],
                            "matched and unmatched work exhaust full gap")
                row.update({"charge": chg_meter, "whole_gap_Wh": actual_gap, "alignments": cases})
                compared[current] = row
            else:
                require(prior["status"] == "return_unobserved", "preserve archived missing return")
            cycles.append(row)
        require(set(compared) == {Q("1/2"), Q("5/2"), Q(5)}, "same complete rate series")
        high, low = (compared[q] for q in (Q(5), Q("1/2")))
        contrasts.append({"cell": cell, "whole_additional_gap_Wh": high["whole_gap_Wh"] - low["whole_gap_Wh"],
                          "alignments": {end: additional(high["alignments"][end], low["alignments"][end])
                                         for end in ("bottom", "top")}})
    require(len(cycles) == len(ledger) == 12 and len(contrasts) == 3, "same registered specimens and cycles")
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin, "cycles": cycles,
            "contrasts": contrasts, "counts": {"cycles": len(cycles), "with_return": 9, "missing_return": 3,
            "matched_bands": 9 * 2 * 5, "additional_gap_bands": 3 * 2 * 5,
            "reconciled_intervals": sum(x["discharge"]["intervals"] + x.get("charge", {}).get("intervals", 0)
                                        for x in cycles)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    parents = upstream(plan)
    freeze = HERE / "freeze.json"
    payload = {"version": plan["version"], "before_first_paired_throughput_scoring": True,
               "files_sha256": {name: digest(HERE / name) for name in FROZEN}}
    if args.action == "freeze":
        with freeze.open("xb") as stream:
            stream.write(encoded(payload))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == payload, "external pin and unchanged throughput study")
    out = HERE / "results"
    capture = args.action == "capture"
    if capture:
        out.mkdir()
        with (out / "first-attempt.json").open("xb") as stream:
            stream.write(encoded({"freeze_sha256": pin, "exclusive": True}))
    value = analyze(plan, pin, *parents)
    result = out / "study.json"
    if capture:
        with result.open("xb") as stream:
            stream.write(encoded(value))
    else:
        require(result.read_bytes() == encoded(value), "byte-identical throughput replay")
    print(json.dumps({"status": "PASS", "counts": value["counts"], "study_sha256": digest(result)}))


if __name__ == "__main__":
    main()
