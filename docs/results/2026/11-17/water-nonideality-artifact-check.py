"""Optional FND-01 envelope check; never computes or changes water properties."""

import argparse
from copy import deepcopy
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys


def encoded(value):
    return json.dumps(value, indent=2, sort_keys=True, allow_nan=False).encode() + b"\n"


def read(root, name, limit):
    path = root
    for part in Path(name).parts:
        path /= part
        if path.is_symlink():
            raise ValueError("symlink input refused")
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError("bounded regular input required")
    return path.read_bytes()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("create", "verify"))
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    from research_contracts.validator import validate, verify_payloads

    payload = read(root, "results/study.json", 2 * 1024 * 1024)
    freeze_raw = read(root, "freeze.json", 64 * 1024)
    freeze = json.loads(freeze_raw)
    claim = json.loads(read(root, "results/capture-claim.json", 64 * 1024))
    report = json.loads(payload)
    assert report["schema_id"] == "en02/water-nonideality/1.0.0"
    assert report["freeze_sha256"] == sha(freeze_raw) == claim["freeze_sha256"]
    assert report["frozen_files"] == freeze["frozen_files"] == claim["frozen_files"]
    artifact = {
        "schema_version": "0.1.0", "artifact_id": "en02-water-nonideality-study-v1",
        "project_id": "EN-02", "artifact_type": "IF97WaterNonidealityReferenceStudy",
        "producer_version": "1.0.0", "payload_path": "results/study.json",
        "payload_sha256": sha(payload), "payload_schema": report["schema_id"],
        "evidence_class": "derived",
        "units": {"temperature": "K", "pressure": "MPa", "specific_energy": "kJ/kg",
                  "specific_entropy_and_heat_capacity": "kJ/(kg K)", "specific_volume": "m3/kg",
                  "sound_speed": "m/s", "compressibility": "dimensionless"},
        "provenance": {"created_at": claim["created_at_utc"], "parent_artifact_ids": [],
            "producer_revision": "sha256:" + freeze["frozen_files"]["study.py"],
            "source_refs": ["urn:sha256:" + sha(freeze_raw),
                "urn:sha256:" + freeze["frozen_files"]["source-contract.json"],
                "https://iapws.org/public/documents/UWTF-/IF97-Rev.pdf"]},
        "limitations": [
            "Pure water IF97 Region2 reference; residual means departure from its own ideal part.",
            "FND-01 validates envelope and raw payload integrity, not water thermodynamics or numerical accuracy.",
            "No formation-reference harmonization, H2/O2 nonideality, full reaction, device performance or empirical validation.",
            "No physical uncertainty, hardware qualification, safety authorization or external publication follows."
        ]
    }
    errors = validate(artifact, "artifact", root=root)
    integrity_errors = verify_payloads(artifact, root=root)
    assert not errors and not integrity_errors, (errors, integrity_errors)
    denied = []
    for field, value in (("payload_sha256", "0" * 64), ("payload_path", "../outside.json"),
                         ("evidence_class", "physically_validated")):
        bad = deepcopy(artifact)
        bad[field] = value
        result = validate(bad, "artifact", root=root)
        assert result, "tampered envelope accepted: " + field
        denied.append({"field": field, "codes": sorted({row["code"] for row in result})})
    data = encoded(artifact)
    target = root / "results/study.json.artifact.json"
    if args.mode == "create":
        with target.open("xb") as stream:
            stream.write(data)
    else:
        assert read(root, "results/study.json.artifact.json", 32 * 1024) == data, "artifact bytes differ"
    print(json.dumps({"status": "PASS_ENVELOPE_ONLY", "mode": args.mode,
        "payload_sha256": sha(payload), "artifact_sha256": sha(data),
        "artifact_bytes": len(data), "exact_artifact_bytes_replayed": args.mode == "verify",
        "envelopes": 1, "tamper_denials": denied,
        "python": sys.version.split()[0], "jsonschema": importlib.metadata.version("jsonschema"),
        "referencing": importlib.metadata.version("referencing"),
        "domain_physics_validated_by_FND": False}, sort_keys=True))


if __name__ == "__main__":
    main()
