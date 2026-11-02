"""Exact replay, independent ledger arithmetic, domain/CLI and FND-01 checks."""

from copy import deepcopy
from decimal import Decimal
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from research_contracts import validate, validate_bundle, verify_payloads
from storage_density.cli import load, main
from storage_density.model import encoded
from scripts.study import ROOT, check_freeze, run, sha
from scripts.export_contracts import build
from scripts.render_report import artifacts


def verify():
    check_freeze()
    for entry in load(ROOT / "docs/sources/package-provenance.json")["files"]:
        assert sha(entry["path"]) == entry["sha256"]
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests/unit"))
    outcome = unittest.TextTestRunner().run(suite)
    assert outcome.wasSuccessful()
    replay = [run(stage, replay=True) for stage in ["pilot", "main"]]
    study = load(ROOT / "results/main/study.json")
    protocol = load(ROOT / "protocols/study.json")
    assert study["scheduled_count"] == protocol["budget"]["maximum_scheduled_rows"] == 816
    blocks = [study["development"], study["holdout"], *study["sensitivity"].values(), *study["stresses"].values()]
    original = load(ROOT / "results/archive/v1/main/study.json")
    old_blocks = [original["development"], original["holdout"], *original["sensitivity"].values(), *original["stresses"].values()]
    assert study["selected_before_holdout"] == original["selected_before_holdout"]
    for block, old in zip(blocks, old_blocks, strict=True):
        assert block["rows"] == old["rows"] and block["effects"] == old["effects"]
    max_residual = Decimal(0)
    statuses = {"feasible": 0, "infeasible": 0, "invalid_input": 0}
    for block in blocks:
        assert len(block["rows"]) == block["scheduled_count"] == block["attempted_count"]
        assert len({(r["duty_id"], r["design_id"]) for r in block["rows"]}) == len(block["rows"])
        for row in block["rows"]:
            statuses[row["status"]] += 1
            a = row["accounting"]
            residual = sum(Decimal(str(a[k])) * sign for k, sign in [("input_Wh", 1), ("delivered_Wh", -1),
                ("auxiliary_Wh", -1), ("ohmic_loss_Wh", -1), ("aging_loss_Wh", -1), ("stored_change_Wh", -1)])
            denominator = max(Decimal(1), sum(Decimal(str(a[k])) for k in ["input_Wh", "delivered_Wh", "auxiliary_Wh", "ohmic_loss_Wh", "aging_loss_Wh"]))
            max_residual = max(max_residual, abs(residual) / denominator)
            assert abs(residual) / denominator < Decimal('.001')
            assert abs(a["requested_Wh"] - a["delivered_Wh"] - a["unmet_Wh"]) < 1e-7
            assert row["unattempted_intervals"] == 0
        for effect in block["effects"]:
            if effect["paired_feasible_count"] != effect["scheduled_count"]:
                assert effect["mean_relative_improvement"] is None
    for block in study["stresses"].values():
        assert all(r["status"] == "infeasible" for r in block["rows"])
    for partition in ["pilot", "development", "holdout"]:
        ids = {s["duty_cycle"]["group_id"] for s in load(ROOT / f"configs/{partition}.json")}
        for other in ["pilot", "development", "holdout"]:
            if other != partition:
                assert not ids.intersection(s["duty_cycle"]["group_id"] for s in load(ROOT / f"configs/{other}.json"))
    docs = build()
    manifests = []
    for path, value in docs.items():
        assert (ROOT / path).read_bytes() == encoded(value)
        if path.startswith("results/contracts/"):
            kind = "artifact" if path.endswith("-artifact.json") else "dataset" if path.endswith("dataset.json") else "experiment" if path.endswith("experiment.json") else "result"
            problems = validate(value, kind, root=ROOT)
            assert not problems, (path, problems)
            manifests.append(value)
    for document in manifests:
        assert not verify_payloads(document, root=ROOT), verify_payloads(document, root=ROOT)
    experiment = docs["results/contracts/experiment.json"]
    for document in (d for d in manifests if "result_id" in d):
        bundle = {"artifact": docs["results/contracts/en02-catalog-artifact.json"],
            "dataset": docs["results/contracts/dataset.json"], "experiment": experiment, "result": document,
            "bindings": {"protocol": {"locator": "protocols/study.json", "sha256": experiment["protocol_sha256"]},
                "dependency_lock": {"locator": "environment.json", "sha256": experiment["dependency_lock_sha256"]}}}
        assert not validate_bundle(bundle, root=ROOT), validate_bundle(bundle, root=ROOT)
        tampered = deepcopy(bundle); tampered["result"]["arm_id"] = "not-registered"
        assert validate_bundle(tampered, root=ROOT)
    bad = deepcopy(next(d for d in manifests if "attempted_count" in d))
    bad["attempted_count"] += 1
    assert validate(bad, "result", root=ROOT)
    with tempfile.TemporaryDirectory(prefix="en02-tamper-") as td:
        root = Path(td); (root / "configs").mkdir()
        (root / "configs/catalog.json").write_text("[]\n")
        manifest = next(d for d in manifests if d.get("artifact_id") == "en02-catalog")
        assert verify_payloads(manifest, root=root)
    output = io.StringIO()
    with redirect_stdout(output):
        assert main(["simulate", str(ROOT / "examples/design.json"), str(ROOT / "examples/duty.json"), str(ROOT / "examples/state.json")]) == 0
    assert encoded(json.loads(output.getvalue())) == (ROOT / "examples/trace.json").read_bytes()
    for path, data in artifacts().items():
        assert (ROOT / path).read_bytes() == data
    ET.parse(ROOT / "reports/pareto.svg")
    import csv
    with (ROOT / "reports/comparison.csv").open() as stream:
        assert len(list(csv.DictReader(stream))) == 816
    return {"status": "PASS", "unit_tests": outcome.testsRun, "replay": replay, "main_status_counts": statuses,
        "main_rows_independently_accounted": 816, "maximum_normalized_decimal_residual": float(max_residual),
        "v1_to_current_numerical_outcomes_unchanged": True,
        "fnd01_envelopes": len(manifests), "contract_payload_tamper_rejected": True,
        "report_table_figure_exact": True, "provider_calls": 0, "fresh_installation": False}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
