"""Generate FND-01 envelopes and a modeled, evidence-limited consumer envelope."""

from storage_density.cli import load
from storage_density.model import CLAIM, design_parameters, encoded
from scripts.study import ROOT, check_freeze, sha, write_once

LIMITS = [CLAIM, "Zero measured specimens, chemistry calibration or lifetime validation.",
          "Accounting-corrected replay of observed v1 outcomes; not independent confirmation.",
          "Joint parameter corners are assumed sensitivity ranges, not probability intervals."]


def build():
    import hashlib
    freeze = check_freeze()
    study = load(ROOT / "results/main/study.json")
    packs = load(ROOT / "configs/catalog.json")
    docs = {}
    def content_sha(path):
        return hashlib.sha256(encoded(docs[path])).hexdigest() if path in docs else sha(path)
    def ref(path, identity, scope="payload"):
        return {"artifact_id": identity, "locator": path, "sha256": content_sha(path), "hash_scope": scope}
    def artifact(path, identity, payload_schema, units):
        return {"schema_version": "0.1.0", "artifact_id": identity, "project_id": "EN-02",
            "artifact_type": payload_schema, "producer_version": "0.1.0", "payload_path": path,
            "payload_sha256": content_sha(path), "payload_schema": payload_schema,
            "evidence_class": "synthetic_fixture", "units": units,
            "provenance": {"source_refs": ["docs/sources/EN-02-storage-density.md", "data/manifests/catalog.json"],
                "created_at": freeze["frozen_at_utc"], "producer_revision": freeze["code_revision"], "parent_artifact_ids": []},
            "limitations": LIMITS}
    envelope = []
    for pack in packs:
        envelope.append({"design_id": pack["design_id"], "parameter_set_id": pack["parameter_set_id"],
            "source_parameter_sha256": content_sha("configs/catalog.json"), "boundary": "installed pack; DC bus",
            "classification": "modeled/evidence-limited hypothetical envelope; not certified",
            "calibration_status": "none", "rating": design_parameters(pack),
            "temperature_assumption": pack["temperature"], "soc_window_fraction": pack["soc_window"],
            "aging_assumption": pack["aging"], "thermal_assumption": pack["thermal"],
            "load_range": "Only explicitly simulated mission profiles; no physical extrapolation authority",
            "limitations": LIMITS})
    docs["results/envelope.json"] = envelope
    for path, identity, schema, units in [
        ("configs/catalog.json", "en02-catalog", "StorageDesign-list-v1", {"mass": "kg", "energy": "Wh", "volume": "L"}),
        ("configs/holdout.json", "en02-holdout", "StorageRequirements-list-v1", {"time": "s", "power": "W"}),
        ("results/main/study.json", "en02-study", "StorageComparison-v1", {"density": "Wh/kg"}),
        ("examples/trace.json", "en02-trace", "StorageTrace-v1", {"power": "W", "temperature": "degC"}),
        ("results/envelope.json", "en02-envelope", "ModeledStorageEnvelope-v1", {"energy": "Wh", "mass": "kg", "volume": "L"})]:
        docs[f"results/contracts/{identity}-artifact.json"] = artifact(path, identity, schema, units)
    docs["results/contracts/dataset.json"] = {"schema_version": "0.1.0", "dataset_id": "en02-mission-holdout-v1", "project_id": "EN-02",
        "payload": ref("configs/holdout.json", "en02-holdout"), "source_url": "urn:en02:authored:mission-recipes-v1",
        "source_version": "1", "accessed_on": "2026-11-02", "evidence_class": "synthetic_fixture",
        "rights": {"status": "permission_confirmed", "basis": "Original authored synthetic mission fixtures; no third-party or personal records.",
            "allowed_uses": ["local reproduction", "pack-accounting sensitivity"], "redistribution": "requires_review"},
        "sensitivity": "synthetic_only", "row_count": 5,
        "splits": [{"name": "holdout", "record_ids": [s["duty_cycle"]["duty_id"] for s in load(ROOT / "configs/holdout.json")]}],
        "split_policy": {"grouping_key": "whole mission profile ID", "time_policy": "Mission-relative contiguous seconds; complete profiles, no timestep split.",
            "deduplication_policy": "Unique whole-profile IDs and digests; shared invented families are acknowledged.",
            "holdout_access_policy": "Selection uses development outcomes only; holdout outcomes generated after freeze. Public recipes are not a blinded empirical sample."},
        "parent_dataset_ids": [], "limitations": LIMITS}
    budget = {"max_model_calls": 0, "max_tool_calls": 0, "max_input_tokens": 0, "max_output_tokens": 0,
        "max_wall_time_ms": 600000, "max_spend": {"amount": 0, "currency": "EUR"}}
    experiment = {"schema_version": "0.1.0", "experiment_id": "en02-main-v3-contract-verification", "project_id": "EN-02",
        "study_stage": "fixture", "protocol_id": study["protocol_id"], "protocol_sha256": sha("protocols/study.json"),
        "code_revision": freeze["code_revision"], "dependency_lock_sha256": sha("environment.json"),
        "input_artifacts": [ref("configs/catalog.json", "en02-catalog"), ref("configs/holdout.json", "en02-holdout")],
        "input_manifests": [ref("results/contracts/en02-catalog-artifact.json", "en02-catalog-manifest", "manifest"),
            ref("results/contracts/dataset.json", "en02-missions-manifest", "manifest")],
        "arms": [{"arm_id": p["design_id"], "kind": "classical", "configuration_ref": "configs/catalog.json",
            "configuration_sha256": sha("configs/catalog.json"), "budget": budget} for p in packs],
        "scenario_ids": [s["duty_cycle"]["duty_id"] for s in load(ROOT / "configs/holdout.json")],
        "seed_policy": "No random generation, sampling or optimizer; exhaustive fixed grid.", "repetitions_per_scenario": 1,
        "independent_unit": "Five authored whole mission profiles; zero independent measured specimens.",
        "split_policy": "Separate pilot/development/holdout complete profile IDs; no timestep splitting.",
        "metrics": [{"metric_id": "relative-useful-density", "definition": "Useful Wh/installed kg relative to matched fixed reference.",
            "unit": "fraction", "direction": "descriptive", "denominator": "Every scheduled held-out mission; incomplete feasible pairs suppress estimate.",
            "aggregation": "Equal-weight mean across five complete paired mission profiles."}],
        "primary_metric_id": "relative-useful-density", "failure_policy": load(ROOT / "protocols/study.json")["failure_policy"],
        "analysis_plan": load(ROOT / "protocols/study.json")["multiplicity"],
        "stopping_rule": load(ROOT / "protocols/study.json")["stopping"], "limitations": LIMITS}
    docs["results/contracts/experiment.json"] = experiment
    for effect in study["holdout"]["effects"]:
        n, feasible = effect["scheduled_count"], effect["feasible_count"]
        docs[f"results/contracts/{effect['design_id']}-result.json"] = {"schema_version": "0.1.0",
            "result_id": "en02-" + effect["design_id"], "project_id": "EN-02", "experiment_id": experiment["experiment_id"],
            "arm_id": effect["design_id"], "metric_id": "relative-useful-density", "evidence_class": "synthetic_fixture",
            "scheduled_count": n, "attempted_count": n, "unattempted_count": 0, "unattempted_reasons": [],
            "valid_count": feasible, "failed_count": n - feasible, "independent_unit_count": n,
            "estimate": {"status": "reported" if effect["mean_relative_improvement"] is not None else "not_estimated",
                "value": effect["mean_relative_improvement"], "unit": "fraction", "method": "Paired descriptive synthetic mission means; no empirical uncertainty."},
            "failures": [] if feasible == n else [{"type": "infeasible or invalid complete mission", "count": n - feasible}],
            "analysis_artifact": ref("results/main/study.json", "en02-study"), "limitations": LIMITS}
    return docs


if __name__ == "__main__":
    for path, value in build().items():
        write_once(path, value)
    print("Exported modeled envelope and FND-01 records")
