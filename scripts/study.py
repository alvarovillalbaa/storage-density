"""Bounded pilot, pre-outcome freeze, matched study and exact deterministic replay."""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import platform
import subprocess
import time

from storage_density import compare, simulate
from storage_density.cli import load
from storage_density.fixtures import catalog, design, scenarios
from storage_density.model import CLAIM, digest, encoded

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def write_once(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    data = encoded(value)
    if target.exists() and target.read_bytes() != data:
        raise ValueError(f"Refusing to overwrite immutable artifact {path}")
    target.write_bytes(data)


def setup():
    write_once("configs/catalog.json", catalog())
    for partition in ["pilot", "development", "holdout"]:
        write_once(f"configs/{partition}.json", scenarios(partition))
    pack = design()
    req = scenarios("pilot")[0]
    write_once("examples/design.json", pack)
    write_once("examples/duty.json", req["duty_cycle"])
    write_once("examples/state.json", req["initial_state"])
    write_once("examples/trace.json", simulate(pack, req["duty_cycle"], req["initial_state"]))


def tracked_inputs():
    paths = [*ROOT.glob("src/**/*.py"), *ROOT.glob("scripts/*.py"), *ROOT.glob("tests/unit/*.py"),
        *ROOT.glob("configs/*.json"), *ROOT.glob("data/manifests/*.json"), ROOT / "environment.json",
        ROOT / "protocols/study.json", ROOT / "docs/references/model.md"]
    return {str(p.relative_to(ROOT)): sha(p.relative_to(ROOT)) for p in sorted(paths)}


def freeze():
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True):
        raise ValueError("Commit code, pilot and protocol before freezing")
    write_once("protocols/freeze.json", {"protocol_id": load(ROOT / "protocols/study.json")["protocol_id"],
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
        "code_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "previous_outcomes_observed": (ROOT / "results/archive/v1/main/study.json").exists(),
        "evidence_stage": load(ROOT / "protocols/study.json").get("evidence_stage", "first frozen synthetic study"),
        "files_sha256": tracked_inputs(), "holdout_outcomes_exist": (ROOT / "results/main/study.json").exists()})
    if load(ROOT / "protocols/freeze.json")["holdout_outcomes_exist"]:
        raise ValueError("Holdout outcome predates freeze")


def check_freeze():
    value = load(ROOT / "protocols/freeze.json")
    if value["files_sha256"] != tracked_inputs() or value["holdout_outcomes_exist"]:
        raise ValueError("Frozen source/input/protocol mismatch")
    return value


def comparison(candidates, requirements, identity):
    return compare({"protocol_id": identity, "reference_design_id": design("A", 16)["design_id"],
        "candidate_catalog": candidates, "scenarios": requirements})


def main_study():
    check_freeze()
    deadline = time.monotonic() + 600
    protocol = load(ROOT / "protocols/study.json")
    packs = load(ROOT / "configs/catalog.json")
    development = comparison(packs, load(ROOT / "configs/development.json"), protocol["protocol_id"] + "-selection")
    eligible = [r for r in development["effects"] if r["mean_relative_improvement"] is not None]
    selected = min(eligible, key=lambda r: (-r["mean_relative_improvement"], r["design_id"]))["design_id"] if eligible else None
    holdout = load(ROOT / "configs/holdout.json")
    confirmation = comparison(packs, holdout, protocol["protocol_id"] + "-holdout")
    variants = {}
    for mode in ["bookkeeping", "maximum-aging", "joint-adverse", "joint-favorable"]:
        changed = deepcopy(packs)
        for pack in changed:
            if mode == "bookkeeping":
                pack["model"] = "bookkeeping"
            elif mode == "maximum-aging":
                pack["aging"]["combination"] = "maximum"
            else:
                factor = 1.2 if mode == "joint-adverse" else .8
                pack["cell"]["resistance_ohm"] *= factor
                pack["mass_kg"] = {k: v * (1.1 if mode == "joint-adverse" else .9) for k, v in pack["mass_kg"].items()}
                pack["thermal"]["heat_capacity_J_kgK"] *= .9 if mode == "joint-adverse" else 1.1
                pack["aging"]["calendar_fraction_per_s"] *= factor
                pack["aging"]["cycle_fraction_per_EFC"] *= factor
            pack["parameter_set_id"] += "-" + mode
        variants[mode] = comparison(changed, holdout, protocol["protocol_id"] + "-" + mode)
    stresses = {}
    for label in ["temperature-outside", "overload", "end-of-life-below-limit", "volume-too-small"]:
        req = deepcopy(holdout[2])
        req["duty_cycle"]["duty_id"] = "stress-" + label
        req["duty_cycle"]["group_id"] = "stress-" + label
        if label == "temperature-outside":
            req["initial_state"]["temperature_C"] = 60.
            for row in req["duty_cycle"]["rows"]:
                row["ambient_C"] = 60.
        elif label == "overload":
            for row in req["duty_cycle"]["rows"]:
                row["load_W"] *= 20
        elif label == "end-of-life-below-limit":
            req["initial_state"].update(soh=.7, calendar_loss_fraction=.3, elapsed_s=3e9)
        else:
            req["max_pack_volume_L"] = 1.
        stresses[label] = comparison(packs, [req], protocol["protocol_id"] + "-" + label)
    ablations = []
    for row in development["rows"]:
        if row["duty_id"].startswith("development-continuous") and "metrics" in row:
            pack = next(d for d in packs if d["design_id"] == row["design_id"])
            cell_mass = pack["cell"]["mass_kg"] * pack["topology"]["parallel"] * pack["topology"]["series"]
            ablations.append({"design_id": row["design_id"], "status": row["status"],
                "nominal_cell_Wh_kg": row["metrics"]["cell_Wh_kg"],
                "useful_per_cell_mass_Wh_kg": row["accounting"]["delivered_Wh"] / cell_mass,
                "useful_per_installed_mass_Wh_kg": row["metrics"]["useful_Wh_kg"],
                "overhead_mass_fraction": 1 - cell_mass / row["metrics"]["mass_kg"],
                "interpretation": "diagnostic accounting ablation, not an operable cells-only pack"})
    effects = [next((r for r in block["effects"] if r["design_id"] == selected), None)
               for block in [confirmation, *variants.values()]]
    conditional_h3 = bool(selected) and all(r and r["mean_relative_improvement"] is not None and r["mean_relative_improvement"] >= .1 for r in effects)
    for block in [confirmation, *variants.values()]:
        for row in (r for r in block["rows"] if r["design_id"] == selected):
            ref = next(r for r in block["rows"] if r["duty_id"] == row["duty_id"] and r["design_id"] == protocol["reference_design_id"])
            conditional_h3 = conditional_h3 and row["status"] == ref["status"] == "feasible" and row["metrics"]["useful_Wh_kg"] >= 1.1 * ref["metrics"]["useful_Wh_kg"]
    blocks = [development, confirmation, *variants.values(), *stresses.values()]
    if time.monotonic() > deadline:
        raise TimeoutError("Study exceeded its 600-second wall-clock ceiling")
    return {"protocol_id": protocol["protocol_id"], "claim_limit": CLAIM,
        "selected_before_holdout": selected, "development": development, "holdout": confirmation,
        "sensitivity": variants, "stresses": stresses, "mass_ablations": ablations,
        "conditional_H3_across_registered_corners": conditional_h3,
        "empirical_H3_established": False, "intervals": "No empirical intervals: joint parameter/model-form sensitivity only.",
        "scheduled_count": sum(b["scheduled_count"] for b in blocks),
        "attempted_count": sum(b["attempted_count"] for b in blocks), "provider_calls": 0, "purchased_spend_EUR": 0}


def run(stage, replay=False):
    started, timer, cpu = datetime.now(timezone.utc).isoformat(), time.perf_counter(), time.process_time()
    if stage == "pilot":
        packs = [design("A", 16), design("B", 8), design("B", 12), design("B", 16)]
        result = comparison(packs, load(ROOT / "configs/pilot.json"), "en02-pilot-v1")
    else:
        result = main_study()
    path = f"results/{stage}/study.json"
    if replay:
        if encoded(result) != (ROOT / path).read_bytes():
            raise ValueError(f"Replay differs from retained {stage} outcomes")
        return {"status": "PASS", "stage": stage, "scheduled_count": result["scheduled_count"]}
    write_once(path, result)
    write_once(f"results/{stage}/resources.json", {"started_at_utc": started,
        "ended_at_utc": datetime.now(timezone.utc).isoformat(), "wall_time_s": time.perf_counter() - timer,
        "cpu_time_s": time.process_time() - cpu, "python": platform.python_version(),
        "scheduled_count": result["scheduled_count"], "attempted_count": result["attempted_count"],
        "provider_calls": 0, "purchased_spend_EUR": 0, "energy_measurement": None,
        "source_identity": check_freeze()["code_revision"] if stage == "main" else "pre-freeze working source; committed with pilot",
        "semantic_input_sha256": {p: sha(p) for p in ["configs/catalog.json", f"configs/{'pilot' if stage == 'pilot' else 'holdout'}.json"]}})
    return {"status": "retained", "stage": stage, "scheduled_count": result["scheduled_count"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["setup", "pilot", "freeze", "main", "replay"])
    args = parser.parse_args()
    if args.action == "setup":
        setup()
    elif args.action == "freeze":
        freeze()
    elif args.action == "replay":
        for stage in ["pilot", "main"]:
            print(run(stage, replay=True))
    else:
        print(run(args.action))
