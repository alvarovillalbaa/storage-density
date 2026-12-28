"""Read-only intake of pinned measured voltage traces, with whole-cell partitions."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

VERSION = "measured-voltage-intake/1.0.0"
MAX_BYTES = 2 * 1024 * 1024


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def load_json(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=_unique_pairs,
                      parse_constant=_reject_nonfinite_json)


def _reject_nonfinite_json(value):
    raise ValueError("nonfinite JSON: " + value)


def _finite(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("nonfinite value")
    return value


def parse_voltage_csv(text, column_id, limits):
    """Audit independent run columns without sorting, filling or joining them."""
    required_limits = {"time_min_h", "time_max_h", "voltage_min_V", "voltage_max_V", "maximum_gap_s"}
    if not isinstance(limits, dict) or set(limits) != required_limits:
        raise ValueError("explicit numeric support required")
    for value in limits.values():
        if type(value) not in (float, int):
            raise ValueError("finite numeric support required")
        try:
            _finite(value)
        except (ValueError, OverflowError) as exc:
            raise ValueError("finite numeric support required") from exc
    if not (0 <= limits["time_min_h"] < limits["time_max_h"] <= 10000 and
            0 <= limits["voltage_min_V"] < limits["voltage_max_V"] <= 10 and
            0 < limits["maximum_gap_s"] <= 3600):
        raise ValueError("unsupported numeric support")
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    expected = [item for i in range(1, 4)
                for item in (f"Timestamp_{i} [h]", f"{column_id}_DC{i} [V]")]
    errors, error_count = [], 0

    def error(code, line, trace=None):
        nonlocal error_count
        error_count += 1
        if len(errors) < 50:
            errors.append({"code": code, "line": line, "trace": trace})

    try:
        if next(reader, None) != expected:
            return {"status": "rejected", "error_count": 1,
                    "errors": [{"code": "header_or_units", "line": 1, "trace": None}], "traces": []}
        states = [{"samples": 0, "start_h": None, "end_h": None, "min_V": None, "max_V": None,
                   "min_interval_s": None, "max_interval_s": None, "ended": False,
                   "trailing_blank_rows": 0, "numeric_trace_hash": hashlib.sha256()}
                  for _ in range(3)]
        rows = 0
        for line, row in enumerate(reader, start=2):
            rows += 1
            if len(row) != 6:
                error("row_width", line)
                continue
            for index, state in enumerate(states):
                time, voltage = (value.strip() for value in row[index * 2:index * 2 + 2])
                if not time and not voltage:
                    state["ended"] = True
                    state["trailing_blank_rows"] += 1
                    continue
                if not time or not voltage:
                    error("unpaired_missing_channel", line, index + 1)
                    continue
                if state["ended"]:
                    error("internal_missing_pair", line, index + 1)
                try:
                    time, voltage = _finite(time), _finite(voltage)
                except (ValueError, OverflowError):
                    error("nonfinite_or_nonnumeric", line, index + 1)
                    continue
                if not limits["time_min_h"] <= time <= limits["time_max_h"]:
                    error("time_domain", line, index + 1)
                    continue
                if not limits["voltage_min_V"] <= voltage <= limits["voltage_max_V"]:
                    error("voltage_domain", line, index + 1)
                if state["end_h"] is not None:
                    interval = (time - state["end_h"]) * 3600
                    if interval <= 0:
                        error("duplicate_or_reversed_time", line, index + 1)
                    elif interval > limits["maximum_gap_s"]:
                        error("sampling_gap", line, index + 1)
                    state["min_interval_s"] = interval if state["min_interval_s"] is None else min(state["min_interval_s"], interval)
                    state["max_interval_s"] = interval if state["max_interval_s"] is None else max(state["max_interval_s"], interval)
                if state["start_h"] is None:
                    state["start_h"] = time
                state["end_h"] = time
                state["samples"] += 1
                state["numeric_trace_hash"].update((time.hex() + "," + voltage.hex() + "\n").encode("ascii"))
                state["min_V"] = voltage if state["min_V"] is None else min(state["min_V"], voltage)
                state["max_V"] = voltage if state["max_V"] is None else max(state["max_V"], voltage)
        for index, state in enumerate(states):
            if state["samples"] < 2:
                error("insufficient_trace", rows + 1, index + 1)
    except csv.Error:
        return {"status": "rejected", "error_count": error_count + 1,
                "errors": errors + [{"code": "malformed_csv", "line": reader.line_num, "trace": None}], "traces": []}
    return {"status": "accepted" if not error_count else "rejected", "error_count": error_count,
            "errors": errors, "csv_data_rows": rows,
            "traces": [{"run": index + 1, "numeric_trace_sha256": state["numeric_trace_hash"].hexdigest(),
                        **{key: value for key, value in state.items() if key not in ("ended", "numeric_trace_hash")}}
                       for index, state in enumerate(states)]}


def validate_partitions(cells):
    if not isinstance(cells, list) or not cells:
        raise ValueError("nonempty whole-cell assignments required")
    for field in ("cell_id", "source_column_id", "file"):
        values = [cell[field] for cell in cells]
        if len(values) != len(set(values)):
            raise ValueError("duplicate or leaking whole-cell assignment: " + field)
    for cell in cells:
        if cell["partition"] not in ("development", "reserved_validation"):
            raise ValueError("unknown whole-cell partition")
        expected = "charge_discharge_voltage_curves__dchg_" + cell["cell_id"].lower() + ".csv"
        if cell["file"] != expected:
            raise ValueError("filename does not bind physical-cell identity")


def duplicate_clusters(results):
    """Find identical complete numeric trajectories; never remove source rows."""
    hashes = {}
    for cell in results:
        if cell["status"] != "accepted":
            continue
        for trace in cell["traces"]:
            hashes.setdefault(trace["numeric_trace_sha256"], []).append(
                {"cell_id": cell["cell_id"], "partition": cell["partition"],
                 "run": trace["run"], "samples": trace["samples"]})
    return [{"numeric_trace_sha256": sha, "members": members,
             "cross_cell": len({member["cell_id"] for member in members}) > 1,
             "cross_partition": len({member["partition"] for member in members}) > 1}
            for sha, members in sorted(hashes.items()) if len(members) > 1]


def _source_path(root, name):
    if not isinstance(name, str) or Path(name).name != name:
        raise ValueError("source filename must be a basename")
    if not (root / "source").resolve().is_relative_to(root):
        raise ValueError("source directory escapes explicit root")
    path = root / "source" / name
    if not path.resolve().is_relative_to((root / "source").resolve()):
        raise ValueError("source escapes explicit root")
    return path


def _read_bound(path):
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("source exceeds 2 MiB intake bound")
    return data


def audit_dataset(root):
    """Read only the explicit local source set; reject identity/integrity failures."""
    root = Path(root).resolve()
    protocol = load_json(root / "protocol.json")
    acquisition = load_json(root / "acquisition.json")
    if protocol["protocol_id"] != "en02-measured-voltage-intake-v1" or protocol["expected_trace_count_per_cell"] != 3:
        raise ValueError("unsupported intake protocol")
    if protocol["declared_units"] != {"time": "h", "voltage": "V"}:
        raise ValueError("unsupported source units")
    if acquisition["source_revision"] != protocol["source_revision"] or acquisition["dataset_doi"] != protocol["dataset_doi"]:
        raise ValueError("source version or DOI mismatch")
    if acquisition["license"] != "CC-BY-4.0" or acquisition["license"] != protocol["license"]:
        raise ValueError("rights not established for this intake")
    validate_partitions(protocol["cells"])
    expected_names = {cell["file"] for cell in protocol["cells"]} | {"SOURCE-LICENSE.txt", "SOURCE-README.md"}
    if set(acquisition["files"]) != expected_names:
        raise ValueError("missing or extra source bindings")
    payloads, integrity = {}, []
    for name in sorted(expected_names):
        path = _source_path(root, name)
        data = _read_bound(path)
        item = acquisition["files"][name]
        sha256 = hashlib.sha256(data).hexdigest()
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if sha256 != item["sha256"] or blob != item["git_blob_sha1"] or len(data) != item["bytes"]:
            raise ValueError("source integrity mismatch: " + name)
        integrity.append({"file": name, "bytes": len(data), "sha256": sha256, "git_blob_sha1": blob})
        payloads[name] = data
    results = []
    for cell in protocol["cells"]:
        binding = acquisition["files"][cell["file"]]
        if cell["expected_bytes"] != binding["bytes"] or cell["git_blob_sha1"] != binding["git_blob_sha1"]:
            raise ValueError("acquisition differs from pre-download identity: " + cell["cell_id"])
        parsed = parse_voltage_csv(payloads[cell["file"]].decode("utf-8"), cell["source_column_id"], protocol["intake_numeric_support"])
        results.append({"cell_id": cell["cell_id"], "partition": cell["partition"], "file": cell["file"], **parsed})
    duplicates = duplicate_clusters(results)
    cross_cell = any(cluster["cross_cell"] for cluster in duplicates)
    cross_partition = any(cluster["cross_partition"] for cluster in duplicates)
    valid_chronology = all(row["status"] == "accepted" for row in results)
    status = "rejected" if not valid_chronology else "evidence_limited" if cross_cell else "accepted_for_intake"
    return {"schema_version": VERSION, "protocol_id": protocol["protocol_id"],
            "protocol_sha256": hashlib.sha256((root / "protocol.json").read_bytes()).hexdigest(),
            "acquisition_sha256": hashlib.sha256((root / "acquisition.json").read_bytes()).hexdigest(),
            "status": status, "integrity": integrity, "cells": results, "source_labeled_cell_count": len(results),
            "source_voltage_trace_count": 3 * len(results),
            "chronology_valid_voltage_trace_count": sum(3 for row in results if row["status"] == "accepted"),
            "duplicate_clusters": duplicates, "independent_specimen_count_established": False,
            "reserved_validation_partition_contaminated": cross_partition,
            "validation_readiness": "denied: shared exact trace crosses cell partitions" if cross_partition else "not_established: intake only",
            "model_calibration_or_validation_completed": False, "blinded_holdout": False,
            "claim_limit": "Measured voltage/time intake only; current and cell-temperature channels absent. Declared ambient conditions are metadata, not measured per-row temperature. No Ah, Wh, Rint, thermal, lifetime, chemistry-superiority or pack-feasibility estimate."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="explicit successor root containing source, protocol and acquisition")
    args = parser.parse_args(argv)
    try:
        result = audit_dataset(args.root)
    except (ValueError, KeyError, TypeError, OSError, UnicodeError, OverflowError) as exc:
        print(json.dumps({"schema_version": VERSION, "status": "invalid_input", "error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    return 0 if result["status"] == "accepted_for_intake" else 1


if __name__ == "__main__":
    raise SystemExit(main())
