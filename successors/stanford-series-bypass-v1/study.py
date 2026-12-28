"""Freeze and replay a voltage-constrained series bypass reconstruction."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from bypass import floor_for_gain, service, stages

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-series-cutoff-v1")
RECEIPT = OWNER / "docs/results/2026/11-25/stanford-series-cutoff-verification.json"
FROZEN = ("README.md", "protocol.json", "bypass.py", "study.py", "audit.py", "tests/test_bypass.py")


def require(condition, label):
    if not condition:
        raise ValueError(label)


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def import_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bind(plan):
    require(digest(RECEIPT) == plan["series_receipt_sha256"], "pinned series receipt")
    receipt = load(RECEIPT)
    require(receipt["source"]["doi"] == plan["dataset_doi"], "same scientific source")
    for name, pin in receipt["files_sha256"].items():
        require(digest(OWNER / name) == pin, f"unchanged series artifact {name}")
    for name, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        require(digest(PARENT / name) == pin, f"unchanged series source {name}")
    sys.path.insert(0, str(PARENT))
    try:
        parent = import_path("series_parent", PARENT / "run.py")
    finally:
        sys.path.pop(0)
    design = load(PARENT / "protocol.json")
    return parent, parent.bind(design), load(PARENT / "results/study.json")


def case(cells, profile, record, plan):
    cutoff = Q(record["cutoff_V"])
    ends = {}
    for key, cell in cells.items():
        state, cutoff_Ah = cell.crossing(cutoff)
        old = record["individual_endpoints"][str(key)]
        require(state == old["state"] and (None if old["stop_Ah"] is None else Q(old["stop_Ah"])) == cutoff_Ah,
                "same cutoff event for each independently tested cell")
        ends[key] = cutoff_Ah
    separate = None if None in ends.values() else sum(cells[k].work(q) for k, q in ends.items())
    expected = record["standalone_sum_Wh"]
    require(separate == (None if expected is None else Q(expected)), "same standalone usable work")
    fixed, bypass = (stages(cells, ends, profile, allowed) for allowed in (False, True))
    lookup = {value: floor_for_gain(fixed, bypass, len(cells), Q(value)) for value in plan["per_bypassed_cell_drop_V"]}
    policies = {}
    for voltage in plan["bus_floors_V"]:
        base = service(cells, fixed, Q(voltage), Q(0))
        arms = {}
        for drop in plan["per_bypassed_cell_drop_V"]:
            result = service(cells, bypass, Q(voltage), Q(drop))
            gain = result["net_work_Wh"] - base["net_work_Wh"]
            missing = None if separate is None else separate - base["net_work_Wh"]
            require(gain >= 0 and (missing is None or missing >= gain), "monotone service and standalone work ceiling")
            if lookup[drop] is not None:
                require((gain > 0) == (Q(voltage) < lookup[drop]), "same exact onset boundary")
            arms[drop] = {**result, "incremental_work_Wh": gain,
                          "available_work_recovery_fraction": gain / missing if missing else None}
        require(all(x["net_work_Wh"] >= y["net_work_Wh"] for x, y in zip(list(arms.values()), list(arms.values())[1:])),
                "higher assumed loss does not improve delivery")
        policies[voltage] = {"fixed": base, "bypass_drop_V": arms}
    require(policies["0"]["fixed"]["net_work_Wh"] == Q(record["first_cell"]["through_Wh"]), "same no-floor first-cell energy")
    if separate is not None:
        require(policies["0"]["bypass_drop_V"]["0"]["net_work_Wh"] == separate, "ideal full usable work closure")
    if cutoff == 3:
        require(policies["18"]["fixed"]["net_work_Wh"] == Q(record["first_cell"]["through_Wh"]), "18 V restores earlier first-cell comparator")
    return {"model": record["model"], "ambient_C": record["ambient_C"], "rate_C": record["label_rate_C"], "cell_floor_V": cutoff,
            "standalone_usable_Wh": separate, "strict_gain_floor_supremum_V": lookup, "bus_floors_V": policies}


def summary(cases, plan):
    output = {}
    for cutoff in plan["cell_cutoffs_V"]:
        group = [r for r in cases if r["cell_floor_V"] == Q(cutoff)]
        output[cutoff] = {}
        for bus in plan["bus_floors_V"]:
            output[cutoff][bus] = {}
            for drop in plan["per_bypassed_cell_drop_V"]:
                policies = [r["bus_floors_V"][bus]["bypass_drop_V"][drop] for r in group]
                gain = [r["incremental_work_Wh"] for r in policies]
                ratios = [r["available_work_recovery_fraction"] for r in policies if r["available_work_recovery_fraction"] is not None]
                output[cutoff][bus][drop] = {"cases": len(group), "positive_gain": sum(x > 0 for x in gain),
                                             "min_incremental_Wh": min(gain), "max_incremental_Wh": max(gain),
                                             "mean_incremental_Wh": sum(gain)/len(gain),
                                             "mean_recovery_fraction": sum(ratios)/len(ratios) if ratios else None,
                                             "cases_with_recovery_denominator": len(ratios),
                                             "stop_counts": Counter(r["status"] for r in policies)}
    return output


def analyze(plan, parents, pin):
    series, parent, prior_series = parents
    prior, original, _ = parent.bind(load(series.PARENT / "protocol.json"))
    source, _ = parent.profiles(prior, original)
    from voltage_profile import Profile
    cases = []
    for row in prior_series["cases"]:
        identities = {cell: source[label, cell][row["ambient_C"], row["label_rate_C"]]
                      for label, cell in sorted(source) if label == row["model"]}
        require(len(identities) == 6, "six accepted standalone cell profiles")
        cases.append(case(identities, Profile, row, plan))
    require(len(cases) == 36 and all(sum(c["cell_floor_V"] == Q(v) for c in cases) == 12 for v in plan["cell_cutoffs_V"]),
            "all registered cell conditions")
    return {"study": plan["version"], "freeze_sha256": pin, "cases": cases, "summary": summary(cases, plan)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    parents = bind(plan)
    freeze = HERE / "freeze.json"
    payload = {"study": plan["version"], "before_first_bypass_scores": True,
               "files_sha256": {p: digest(HERE / p) for p in FROZEN}}

    def save(path, record):
        raw = (json.dumps(record, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()
        if args.operation == "replay":
            require(path.read_bytes() == raw, f"exact replay {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(raw)

    if args.operation == "freeze":
        save(freeze, payload)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == payload, "external pin and unchanged bypass study")
    out = HERE / "results"
    if args.operation == "capture":
        out.mkdir()
    save(out / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    data = analyze(plan, parents, pin)
    save(out / "study.json", data)
    print(json.dumps({"status": "PASS", "study_sha256": digest(out / "study.json"), "cases": len(data["cases"])}))


if __name__ == "__main__":
    main()
