"""Capture or replay withheld-current LG M50 voltage and energy forecasts."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import runpy
from statistics import mean
import sys

from voltage_profile import Profile, cutoff_error, prediction, voltage_error


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = HERE.parent / "m50-lab-transfer-v1"
PARSER = HERE.parent / "m50-energy-recovery-v1"
THROUGHPUT = HERE.parent / "m50-throughput-gap-v1"
RECEIPT = OWNER / "docs/results/2026/11-25/m50-throughput-gap-verification.json"
FROZEN = ("README.md", "protocol.json", "run.py", "voltage_profile.py", "tests/test_voltage_profile.py")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def to_encodable(value):
    if isinstance(value, Q):
        micro = round(value * 10**6)
        units, decimal = divmod(abs(micro), 10**6)
        return f"{'-' if micro < 0 else ''}{units}.{decimal:06d}"
    raise TypeError(type(value))


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, default=to_encodable) + "\n").encode()


def binds(folder, pin, names):
    path = folder / "freeze.json"
    require(digest(path) == pin, f"accepted freeze {folder.name}")
    expected = load(path)["files_sha256"]
    for name in names:
        require(digest(folder / name) == expected[name], f"unchanged {folder.name}/{name}")


def upstream(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "accepted throughput verification")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS", "verified throughput evidence")
    ledger = THROUGHPUT / "results/study.json"
    require(digest(ledger) == receipt["study_sha256"], "unchanged throughput ledger")
    binds(THROUGHPUT, receipt["freeze_sha256"], ("work.py",))
    binds(PARSER, plan["parser_freeze_sha256"], ("run.py", "meter.py", "protocol.json"))
    names = ("chen.py", "source-manifest.json", *(f"source/LGM50_cell{c}.csv" for c in plan["cells"]))
    binds(SOURCE, plan["source_freeze_sha256"], names)
    source = load(SOURCE / "source-manifest.json")
    require(source["doi"] == plan["source_doi"] and source["license"] == "CC BY 4.0",
            "publisher identification and license")
    return source, load(ledger), load(PARSER / "protocol.json")


def profiles(plan, source, ledger, original):
    sys.path.insert(0, str(PARSER))
    try:
        reader = runpy.run_path(str(PARSER / "run.py"))
    finally:
        sys.path.pop(0)
    header = runpy.run_path(str(SOURCE / "chen.py"))["HEADER"]
    curve = runpy.run_path(str(THROUGHPUT / "work.py"))["curve"]
    accounted = {(row["cell"], Q(row["current_A"])): row for row in ledger["cycles"]}
    observed, detail = {}, []
    for spec in source["files"]:
        cell = Path(spec["filename"]).stem.removeprefix("LGM50_cell")
        stages = reader["records"](spec, header)
        observed[cell] = {}
        for amps, step in plan["step_by_ampere"].items():
            current = Q(amps)
            samples = reader["checked_stage"](stages[step], ("D",), "133", original["metrology"])
            parts = curve(samples)
            p = Profile((Q(0), *(s.hi for s in parts)), (parts[0].v0, *(s.v1 for s in parts)))
            prior = accounted[cell, current]
            reconciliation = prior["discharge"]
            require(p.charge[-1] == Q(reconciliation["Ah"])
                    and len(parts) == reconciliation["intervals"]
                    and p.work(p.charge[-1]) == Q(reconciliation["charge_linear_Wh"]),
                    "exact work and charge reconciliation to prior ledger")
            observed[cell][current] = p
            detail.append({"cell": cell, "current_A": amps, "step": step, "intervals": len(parts),
                           "Ah": p.charge[-1], "elapsed_s": samples[-1].test_s - samples[0].test_s,
                           "return_status": prior["status"]})
    require(set(observed) == set(plan["cells"]) and len(detail) == len(accounted) == 12,
            "complete cell and rate roles")
    return observed, detail


def score(plan, archive):
    lo, hi = map(Q, plan["anchor_A"])
    anchors = {cell: (curves[lo], curves[hi]) for cell, curves in archive.items()}
    output = []
    for query in plan["query_A"]:
        current = Q(query)
        weight = (current - lo) / (hi - lo)
        for cell in plan["cells"]:
            donors = {key: curves[current] for key, curves in archive.items() if key != cell}
            arms = prediction(anchors, donors, cell, weight)
            observed = archive[cell][current]
            metrics = {}
            for key, predicted in arms.items():
                cutoffs = {v: cutoff_error(predicted, observed, Q(v)) for v in plan["cutoffs_V"]}
                for row in cutoffs.values():
                    if "signed_Wh" in row:
                        row["within_0_25_Wh_and_0_10_Ah"] = (
                            abs(row["signed_Wh"]) <= Q(1, 4) and abs(row["signed_Ah"]) <= Q(1, 10))
                metrics[key] = {"voltage": voltage_error(predicted, observed), "cutoffs": cutoffs}
            output.append({"query_A": query, "cell": cell, "donors": sorted(donors), "weight": str(weight),
                           "prediction_support_Ah": arms["local_affine"].charge[-1], "arms": metrics})
    return output


def summarize(plan, cases):
    arms = list(cases[0]["arms"])
    report = {}
    for rate in plan["query_A"]:
        rows = [r["arms"] for r in cases if r["query_A"] == rate]
        cutoffs = {}
        for key in plan["cutoffs_V"]:
            records = [{arm: a["cutoffs"][key] for arm, a in r.items()} for r in rows]
            matched = [r for r in records if all("signed_Wh" in r[arm] for arm in arms)]
            paired = [abs(r["donor_corrected"]["signed_Wh"]) - abs(r["local_affine"]["signed_Wh"])
                      for r in records if all("signed_Wh" in r[a] for a in ("donor_corrected", "local_affine"))]
            cutoffs[key] = {
                "common_crossing_cells": len(matched),
                "paired_corrected_minus_local_cells": len(paired),
                "strict_improvements": sum(d < 0 for d in paired), "strict_losses": sum(d > 0 for d in paired),
                "arms": {a: {"MAE_Wh": mean(abs(r[a]["signed_Wh"]) for r in matched) if matched else None,
                             "observed_and_predicted_crossing_cells": sum("signed_Wh" in r[a] for r in records),
                             "within_joint_tolerance_cells": sum(r[a].get("within_0_25_Wh_and_0_10_Ah", False)
                                                                 for r in records)}
                         for a in arms},
            }
        report[rate] = {"cutoffs": cutoffs,
                        "mean_profile_MAE_V": {a: mean(r[a]["voltage"]["MAE_V"] for r in rows) for a in arms}}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    parents = upstream(plan)
    freeze = HERE / "freeze.json"
    payload = {"version": plan["version"], "before_first_rate_scoring": True,
               "files_sha256": {name: digest(HERE / name) for name in FROZEN}}
    if args.action == "freeze":
        with freeze.open("xb") as stream:
            stream.write(encoded(payload))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == payload, "external pin and unchanged transfer study")
    out = HERE / "results"
    capture = args.action == "capture"
    if capture:
        out.mkdir()

    def retain(name, value):
        path = out / name
        if capture:
            with path.open("xb") as stream:
                stream.write(encoded(value))
        else:
            require(path.read_bytes() == encoded(value), f"byte-identical replay {name}")

    retain("first-attempt.json", {"freeze_sha256": pin, "exclusive": True})
    archive, detail = profiles(plan, *parents)
    cases = score(plan, archive)
    retained = {"status": "PASS", "version": plan["version"], "freeze_sha256": pin, "source_roles": detail,
                "cases": cases, "summary": summarize(plan, cases)}
    retain("study.json", retained)
    print(json.dumps({"status": "PASS", "case_count": len(cases), "study_sha256": digest(out / "study.json")}))


if __name__ == "__main__":
    main()
