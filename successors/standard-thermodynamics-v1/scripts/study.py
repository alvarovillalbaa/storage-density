"""Freeze before four-output reference study; preserve immutable first evidence."""
import argparse
from datetime import datetime, timezone
from decimal import localcontext
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(HERE / "src"))
import standard_thermodynamics_v1 as model


def read(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=model._unique)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("xb") as stream:
        stream.write(model.encoded(value))


def sources():
    return sorted([*HERE.glob("src/*.py"), *HERE.glob("tests/*.py"), *HERE.glob("scripts/*.py"),
                   HERE / "reference.json", HERE / "protocol.json", HERE / "schema.json"])


def prior_work():
    # Hash existing evidence in place; never copy it into the successor.
    paths = [*ROOT.glob("src/**/*.py"), *ROOT.glob("tests/unit/*.py"), *ROOT.glob("scripts/*.py"),
             *ROOT.glob("experiments/**/*.json"), *ROOT.glob("protocols/**/*.json")]
    for name in ("chemistry-screening-v1", "measured-voltage-intake-v1"):
        paths += [p for p in (ROOT / "successors" / name).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    paths += [p for p in (ROOT / "results").rglob("*") if p.is_file()]
    return sorted(set(paths))


def freeze():
    model.reference()
    write(HERE / "freeze.json", {"schema_version": model.VERSION, "frozen_at": datetime.now(timezone.utc).isoformat(),
        "source": {str(p.relative_to(ROOT)): digest(p) for p in sources()},
        "prior_work": {str(p.relative_to(ROOT)): digest(p) for p in prior_work()}})


def check_bindings():
    frozen = read(HERE / "freeze.json")
    if frozen["schema_version"] != model.VERSION or set(frozen["source"]) != {str(p.relative_to(ROOT)) for p in sources()}:
        raise ValueError("successor version/source inventory changed")
    for group in ("source", "prior_work"):
        for name, expected in frozen[group].items():
            if digest(ROOT / name) != expected:
                raise ValueError("frozen source/evidence changed: " + name)
    model.reference()


def execute():
    check_bindings()
    protocol = read(HERE / "protocol.json")
    slots = [(phase + "-oxygen-" + supply, phase, supply) for phase in ("liquid", "ideal_gas") for supply in ("onboard", "external")]
    if [s[0] for s in slots] != protocol["scheduled_outputs"]:
        raise ValueError("registered output matrix changed")
    rows, payloads = [], {}
    for identity, phase, supply in slots:
        try:
            payload = model.calculate(model.request(phase, supply))
            thermo = payload["thermodynamics"]
            # A separately tabulated, rounded Gf is an arithmetic cross-check,
            # not a second independent measurement or confidence interval.
            product = "H2O_l" if phase == "liquid" else "H2O_g"
            oracle = model.decimal(model.reference()["species"][product]["independent_rounded_formation_gibbs_J_mol"])
            with localcontext(model.arithmetic_context()):
                residual = abs(model.decimal(thermo["reaction_gibbs_J_mol_water"]) - oracle)
            if residual >= 1:
                raise ValueError("JANAF rounded Gf disagreement exceeds1J/mol display tolerance")
            payloads[identity] = payload
            rows.append({"output_id": identity, "status": "completed", "payload_sha256": model.sha(model.encoded(payload)),
                         "independent_rounded_Gf_absolute_residual_J_mol": str(residual)})
        except Exception as exc:
            rows.append({"output_id": identity, "status": "failed", "error_type": type(exc).__name__, "error": str(exc)})
    return {"schema_version": model.VERSION, "scheduled": 4, "attempted": len(rows), "failed": sum(r["status"] != "completed" for r in rows),
            "evidence_class": "sourced_standard_state_calculation", "measured_devices": 0, "rows": rows}, payloads


def record():
    if (HERE / "receipt.json").exists() or (HERE / "results").exists():
        raise ValueError("immutable first outputs already exist")
    result, payloads = execute()
    for identity, payload in payloads.items():
        write(HERE / "results" / (identity + ".json"), payload)
    write(HERE / "results" / "diagnostics.json", result)
    receipt = {"schema_version": model.VERSION, "recorded_at": datetime.now(timezone.utc).isoformat(),
        "freeze_sha256": digest(HERE / "freeze.json"), "diagnostics_sha256": digest(HERE / "results/diagnostics.json"),
        "payloads": {identity: {"path": "results/" + identity + ".json", "sha256": digest(HERE / "results" / (identity + ".json"))} for identity in payloads},
        "scheduled": 4, "failed": result["failed"], "measured_devices": 0,
        "claim_limit": "Standard-state thermodynamic calculation; no actual efficiency/installation/aircraft performance."}
    write(HERE / "receipt.json", receipt)
    return result


def replay():
    receipt = read(HERE / "receipt.json")
    if receipt["schema_version"] != model.VERSION or receipt["freeze_sha256"] != digest(HERE / "freeze.json") or receipt["diagnostics_sha256"] != digest(HERE / "results/diagnostics.json"):
        raise ValueError("receipt binding mismatch")
    actual, payloads = execute()
    if actual != read(HERE / "results/diagnostics.json") or set(payloads) != set(receipt["payloads"]):
        raise ValueError("diagnostic replay mismatch")
    for identity, payload in payloads.items():
        artifact = receipt["payloads"][identity]
        path = HERE / artifact["path"]
        if digest(path) != artifact["sha256"] or payload != read(path):
            raise ValueError("payload replay mismatch: " + identity)
    return {"status": "PASS", "scheduled": actual["scheduled"], "failed": actual["failed"], "payloads_recomputed": len(payloads)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("freeze", "run", "replay", "check-bindings"))
    args = parser.parse_args()
    print({"freeze": freeze, "run": record, "replay": replay, "check-bindings": check_bindings}[args.command]())
