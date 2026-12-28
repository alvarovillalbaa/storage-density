"""Exclusive source-bound water study; self-tests mock every property call."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import sys
import tempfile
import types
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
SCHEMA = "en02/water-nonideality/1.0.0"
PROTOCOL_ID = "en02-water-nonideality-v1"
FROZEN_FILES = ("README.md", "reference.md", "coefficients.json", "benchmarks.json", "matrix.json",
                "protocol.json", "source-contract.json", "sources/IF97-Rev.pdf", "thermodynamics.py",
                "tests/test_thermodynamics.py", "study.py", "independent_check.py")
INPUT_FILES = ("coefficients.json", "benchmarks.json", "matrix.json", "protocol.json", "source-contract.json")
MAX_BYTES = 2 * 1024 * 1024
LOADED_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result

    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)

    result = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
    pending = [result]
    while pending:
        value = pending.pop()
        if isinstance(value, float):
            require(math.isfinite(value), "nonfinite decoded JSON number")
        elif isinstance(value, dict):
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
    return result


def confined_file(base, name, maximum=MAX_BYTES):
    require(isinstance(name, str) and name and "\\" not in name and not Path(name).is_absolute()
            and all(part not in {"", ".", ".."} for part in name.split("/")), "confined relative filename required")
    path = base
    for part in name.split("/"):
        path = path / part
        require(not path.is_symlink(), "symlink input refused: " + name)
    require(path.is_file() and path.resolve().is_relative_to(base.resolve()), "regular confined file required: " + name)
    require(path.stat().st_size <= maximum, "input exceeds byte bound: " + name)
    raw = path.read_bytes()
    require(len(raw) <= maximum, "input grew beyond byte bound: " + name)
    return raw


def expected_cases():
    return [{"case_id": "T" + temperature + "-p" + pressure,
             "input": {"temperature_K": temperature, "pressure_MPa": pressure}}
            for temperature in ("500", "700", "1000") for pressure in ("0.01", "0.1", "1")]


def input_checks(base, raw):
    values = {name: strict_json(raw[name]) for name in INPUT_FILES}
    matrix, protocol, contract = (values[name] for name in ("matrix.json", "protocol.json", "source-contract.json"))
    require(set(matrix) == {"schema_id", "case_count", "cases"}
            and matrix.get("schema_id") == "en02/water-nonideality-matrix/1.0.0"
            and type(matrix.get("case_count")) is int and matrix["case_count"] == 9
            and matrix.get("cases") == expected_cases(),
            "exact ordered nine-state matrix required")
    require(protocol.get("schema_id") == SCHEMA and protocol.get("protocol_id") == PROTOCOL_ID
            and protocol.get("matrix_file") == "matrix.json" and type(protocol.get("scheduled_cases")) is int
            and protocol["scheduled_cases"] == 9
            and protocol.get("bounds", {}).get("primary_report_max_bytes") == MAX_BYTES,
            "registered protocol identity/count/byte bound differs")
    require(contract.get("schema_id") == SCHEMA and contract.get("contract_id") == "en02-water-nonideality-source-v1"
            and contract.get("frozen_files") == list(FROZEN_FILES), "exact twelve-file source contract required")
    transcription = contract["transcription"]
    require(transcription["coefficients_sha256"] == sha(raw["coefficients.json"])
            and transcription["benchmarks_sha256"] == sha(raw["benchmarks.json"]), "transcription raw pins differ")
    coefficients, benchmarks = values["coefficients.json"], values["benchmarks.json"]
    require([len(coefficients[key]) for key in ("ideal", "residual", "b23", "saturation")] == [9, 43, 3, 10]
            and [row["i"] for row in coefficients["ideal"]] == list(range(1, 10))
            and [row["i"] for row in coefficients["residual"]] == list(range(1, 44)), "coefficient denominator/order differs")
    require(len(benchmarks["states"]) == 3 and all(len(row["properties"]) == 6 for row in benchmarks["states"])
            and len(benchmarks["saturation"]) == 3 and len(benchmarks["b23"]) == 1,
            "public computational benchmark denominator differs")
    require(transcription["counts"] == {"ideal": 9, "residual": 43, "b23": 3, "saturation": 10,
            "official_property_cells": 18, "official_saturation_cells": 3, "official_b23_cells": 1},
            "declared transcription counts differ")
    source = contract["source"]
    require(source["path"] == "sources/IF97-Rev.pdf" and source["sha256"] == sha(raw[source["path"]])
            and source["bytes"] == len(raw[source["path"]]), "official source raw pin/size differs")
    previous = contract["previous_reference"]
    for role, name in (("freeze", "freeze.json"), ("reference", "reference.json"), ("receipt", "results/receipt.json")):
        require(previous[role + "_path"] == "../gas-thermodynamics-v1/" + name, "previous reference role differs")
        require(sha(confined_file(base.parent, "gas-thermodynamics-v1/" + name)) == previous[role + "_sha256"],
                "previous reference provenance bytes differ: " + role)
    return values


def source_bytes(base):
    raw = {name: confined_file(base, name) for name in FROZEN_FILES}
    require(sum(map(len, raw.values())) <= 4 * MAX_BYTES, "scientific source closure exceeds bound")
    input_checks(base, raw)
    return raw


def seal(base=HERE):
    require(not (base / "freeze.json").exists(), "source freeze already exists")
    require(not any((base / "results" / name).exists() for name in
                    ("capture-claim.json", "study.json", "capture-failure.json")), "attempt/output predates source seal")
    raw = source_bytes(base)
    require(sha(raw["study.py"]) == LOADED_SHA256, "loaded study implementation drift")
    value = {"schema_id": "en02/water-nonideality-freeze/1.0.0", "protocol_id": PROTOCOL_ID,
             "frozen_files": {name: sha(data) for name, data in raw.items()},
             "frozen_file_bytes": {name: len(data) for name, data in raw.items()},
             "created_at_utc": datetime.now(timezone.utc).isoformat()}
    data = canonical(value) + b"\n"
    with (base / "freeze.json").open("xb") as stream:
        stream.write(data)
    return {"status": "SEALED_SOURCE_ONLY", "files": len(raw), "freeze_sha256": sha(data), "bytes": len(data)}


def verified_sources(expected, base=HERE):
    require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected), "external raw freeze SHA256 required")
    freeze_raw = confined_file(base, "freeze.json")
    require(sha(freeze_raw) == expected, "external source freeze digest differs")
    freeze = strict_json(freeze_raw)
    raw = source_bytes(base)
    validate_manifest(freeze, raw, LOADED_SHA256)
    return freeze, raw, input_checks(base, raw)


def validate_manifest(freeze, raw, driver_sha256):
    require(set(freeze) == {"schema_id", "protocol_id", "frozen_files", "frozen_file_bytes", "created_at_utc"}
            and freeze.get("schema_id") == "en02/water-nonideality-freeze/1.0.0"
            and freeze.get("protocol_id") == PROTOCOL_ID
            and isinstance(freeze.get("frozen_files"), dict) and set(freeze["frozen_files"]) == set(FROZEN_FILES)
            and isinstance(freeze.get("frozen_file_bytes"), dict) and set(freeze["frozen_file_bytes"]) == set(FROZEN_FILES),
            "exact twelve-file freeze identity required")
    for name, data in raw.items():
        require(freeze["frozen_files"][name] == sha(data)
                and type(freeze["frozen_file_bytes"][name]) is int
                and freeze["frozen_file_bytes"][name] == len(data), "frozen source raw hash/bytes differ: " + name)
    require(sha(raw["study.py"]) == driver_sha256, "loaded study implementation drift")


def claim_bindings(freeze_sha256, files, raw):
    return {"schema_id": "en02/water-nonideality-claim/1.0.0", "freeze_sha256": freeze_sha256,
            "frozen_files": files, "input_files_sha256": {name: sha(raw[name]) for name in INPUT_FILES}}


def acquire_claim(base, bindings):
    results = base / "results"
    require(not results.is_symlink(), "symlink results directory refused")
    results.mkdir(exist_ok=True)
    require(not any((results / name).exists() for name in ("study.json", "capture-failure.json")),
            "first output/failure already exists")
    value = {**bindings, "status": "started", "created_at_utc": datetime.now(timezone.utc).isoformat(),
             "runtime": {"python": platform.python_version(), "implementation": sys.implementation.name}}
    with (results / "capture-claim.json").open("xb") as stream:
        stream.write(canonical(value) + b"\n")


def validate_output(output, request, files, coefficients):
    require(isinstance(output, dict) and output.get("schema_id") == "en02/water-nonideality-state/1.0.0"
            and all(output.get(key) == value for key, value in request.items()), "primary output schema/input identity differs")
    require(output.get("source") == {"dataset_id": coefficients["dataset_id"],
            "coefficient_sha256": files["coefficients.json"], "implementation_sha256": files["thermodynamics.py"],
            "source_url": coefficients["source_url"]},
            "primary source provenance differs")
    require(output.get("input_sha256") == sha(canonical(request)) and output.get("physical_validation") is False
            and type(output.get("precision")) is int and output["precision"] == 70
            and type(output.get("new_measurements")) is int and output["new_measurements"] == 0
            and output.get("control_authority") == "none",
            "primary input digest/physical claim differs")
    fields = {"g_kJ_kg", "h_kJ_kg", "u_kJ_kg", "s_kJ_kg_K", "cp_kJ_kg_K", "v_m3_kg", "z"}
    derivatives = {"gamma", "gamma_pi", "gamma_pipi", "gamma_tau", "gamma_tautau", "gamma_pitau"}
    records = []
    for kind in ("ideal", "residual", "total"):
        record = output.get(kind)
        require(isinstance(record, dict) and set(record) == (fields | {"cv_kJ_kg_K", "w_m_s"} if kind == "total" else fields),
                "complete property field denominator required: " + kind)
        records.append(record)
    require(isinstance(output.get("derivatives"), dict) and set(output["derivatives"]) == {"ideal", "residual"},
            "both derivative records required")
    for record in output["derivatives"].values():
        require(isinstance(record, dict) and set(record) == derivatives, "complete derivative field denominator required")
        records.append(record)
    for record in records:
        for token in record.values():
            require(isinstance(token, str) and 0 < len(token) <= 256
                    and re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", token),
                    "finite bounded property decimal string required")
            value = Decimal(token)
            require(value.is_finite() and (not value or abs(value.adjusted()) <= 200), "unsupported property numeric range")
    strict_json(canonical(output))


def build_report(evaluate, matrix, files, freeze_sha256, coefficients):
    require(set(matrix) == {"schema_id", "case_count", "cases"}
            and matrix.get("schema_id") == "en02/water-nonideality-matrix/1.0.0"
            and type(matrix.get("case_count")) is int and matrix["case_count"] == 9
            and matrix.get("cases") == expected_cases(), "exact nine attempt roles required")
    rows = []
    for case in matrix["cases"]:
        request = deepcopy(case["input"])
        row = {"case_id": case["case_id"], "input": request}
        try:
            output = evaluate(request["temperature_K"], request["pressure_MPa"])
            strict_json(canonical(output))
            row["output"] = output
            validate_output(output, request, files, coefficients)
            row.update(status="ok")
        except Exception as exc:
            row.update(status="failed", error={"class": type(exc).__name__, "reason": str(exc)[:8192]})
        rows.append(row)
    return {"schema_id": SCHEMA, "freeze_sha256": freeze_sha256, "frozen_files": files,
            "case_count": len(rows), "cases": rows}


def load_primary(raw, base=HERE):
    name = "_en02_water_sealed_" + sha(raw)[:16]
    module = types.ModuleType(name)
    module.__file__ = str(base / "thermodynamics.py")
    sys.modules[name] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module.evaluate


def serialize_report(value, maximum=MAX_BYTES):
    raw = canonical(value) + b"\n"
    require(len(raw) <= maximum, "complete report exceeds registered two-MiB bound; full computed payload not retained")
    return raw


def validate_claim(claim, bindings):
    require(claim.get("status") == "started" and all(claim.get(k) == v for k, v in bindings.items()),
            "first claim/freeze/input identity differs")
    require(isinstance(claim.get("created_at_utc"), str), "claim creation instant required")
    created = datetime.fromisoformat(claim["created_at_utc"])
    require(created.tzinfo is not None and created.utcoffset() is not None, "claim creation instant must be aware")


def validate_first_report(report, bindings, coefficients):
    require(set(report) == {"schema_id", "freeze_sha256", "frozen_files", "case_count", "cases"}
            and report.get("schema_id") == SCHEMA and report.get("freeze_sha256") == bindings["freeze_sha256"]
            and report.get("frozen_files") == bindings["frozen_files"] and type(report.get("case_count")) is int
            and report["case_count"] == 9 and isinstance(report.get("cases"), list) and len(report["cases"]) == 9,
            "first report schema/source/count differs")
    for row, expected in zip(report["cases"], expected_cases()):
        require(isinstance(row, dict) and row.get("case_id") == expected["case_id"]
                and row.get("input") == expected["input"], "first report case order/input differs")
        if row.get("status") == "ok":
            require(set(row) == {"case_id", "input", "status", "output"}, "first successful wrapper fields differ")
            validate_output(row["output"], row["input"], bindings["frozen_files"], coefficients)
        else:
            require(row.get("status") == "failed"
                    and set(row) in ({"case_id", "input", "status", "error"}, {"case_id", "input", "status", "error", "output"})
                    and isinstance(row.get("error"), dict) and set(row["error"]) == {"class", "reason"}
                    and isinstance(row["error"]["class"], str) and row["error"]["class"]
                    and isinstance(row["error"]["reason"], str), "first failure wrapper/cause differs")


def run(mode, freeze_sha256, base=HERE, loader=load_primary):
    freeze, raw, values = verified_sources(freeze_sha256, base)
    bindings = claim_bindings(freeze_sha256, freeze["frozen_files"], raw)
    result_path, failure_path = (base / "results" / name for name in ("study.json", "capture-failure.json"))
    claimed = False
    try:
        if mode == "capture":
            acquire_claim(base, bindings)
            claimed = True
        else:
            require(mode == "replay" and result_path.is_file() and not failure_path.exists(),
                    "no full first report; unknown/diagnostic failure cannot restart evaluation")
            claim = strict_json(confined_file(base, "results/capture-claim.json"))
            validate_claim(claim, bindings)
            first_raw = confined_file(base, "results/study.json")
            validate_first_report(strict_json(first_raw), bindings, values["coefficients.json"])
        report = build_report(loader(raw["thermodynamics.py"], base), values["matrix.json"], freeze["frozen_files"],
                              freeze_sha256, values["coefficients.json"])
        data = serialize_report(report)
        if mode == "capture":
            with result_path.open("xb") as stream:
                stream.write(data)
        else:
            require(first_raw == data, "complete first report bytes differ")
        failures = sum(row["status"] == "failed" for row in report["cases"])
        return {"mode": mode, "status": "PASS" if not failures else "RETAINED_CASE_FAILURES", "cases": 9,
                "ok": 9 - failures, "failed": failures, "bytes": len(data), "sha256": sha(data),
                "exact_first_bytes_match": mode == "replay"}, 0 if not failures else 1
    except BaseException as exc:
        if claimed:
            failure = {"schema_id": "en02/water-nonideality-capture-failure/1.0.0", "freeze_sha256": freeze_sha256,
                       "status": "failed_after_exclusive_claim", "error": {"class": type(exc).__name__, "reason": str(exc)[:8192]},
                       "complete_report_available": result_path.is_file(), "automatic_restart_allowed": False,
                       "full_computed_payload_retained": False}
            try:
                with failure_path.open("xb") as stream:
                    stream.write(canonical(failure) + b"\n")
            except OSError:
                pass
        raise


def self_test():
    files = {name: "a" * 64 for name in FROZEN_FILES}
    matrix = {"schema_id": "en02/water-nonideality-matrix/1.0.0", "case_count": 9, "cases": expected_cases()}
    coefficients = {"dataset_id": "authored-mock-only", "source_url": "urn:authored:mock"}

    def fake(t, p):
        request = {"temperature_K": t, "pressure_MPa": p}
        return {"schema_id": "en02/water-nonideality-state/1.0.0", **request,
                "source": {"dataset_id": coefficients["dataset_id"], "coefficient_sha256": files["coefficients.json"],
                           "implementation_sha256": files["thermodynamics.py"], "source_url": coefficients["source_url"]},
                "input_sha256": sha(canonical(request)), "physical_validation": False, "precision": 70,
                "new_measurements": 0, "control_authority": "none",
                **{kind: {key: "0" for key in ("g_kJ_kg", "h_kJ_kg", "u_kJ_kg", "s_kJ_kg_K", "cp_kJ_kg_K", "v_m3_kg", "z")}
                   for kind in ("ideal", "residual")},
                "total": {key: "0" for key in ("g_kJ_kg", "h_kJ_kg", "u_kJ_kg", "s_kJ_kg_K", "cp_kJ_kg_K", "v_m3_kg", "z", "cv_kJ_kg_K", "w_m_s")},
                "derivatives": {kind: {key: "0" for key in ("gamma", "gamma_pi", "gamma_pipi", "gamma_tau", "gamma_tautau", "gamma_pitau")}
                                for kind in ("ideal", "residual")}}

    checks = 0
    good = build_report(fake, matrix, files, "b" * 64, coefficients)
    assert good["case_count"] == 9 and len(good["cases"]) == 9 and all(r["status"] == "ok" for r in good["cases"])
    checks += 1
    def one_failure(t, p):
        if t == "700" and p == "0.1":
            raise ValueError("authored retained failure")
        return fake(t, p)
    bad = build_report(one_failure, matrix, files, "b" * 64, coefficients)
    assert len(bad["cases"]) == 9 and sum(r["status"] == "failed" for r in bad["cases"]) == 1
    checks += 1
    for altered in ({**matrix, "case_count": 8}, {**matrix, "case_count": 9.0}, {**matrix, "schema_id": "wrong"},
                    {**matrix, "unknown": True},
                    {**matrix, "cases": list(reversed(matrix["cases"]))},
                    {**matrix, "cases": matrix["cases"][:-1] + [matrix["cases"][0]]}):
        try:
            build_report(fake, altered, files, "b" * 64, coefficients)
        except ValueError:
            checks += 1
        else:
            raise AssertionError("forged matrix accepted")
    for key, value in (("schema_id", "forged"), ("input_sha256", "c" * 64), ("physical_validation", True)):
        def forged(t, p):
            return {**fake(t, p), key: value}
        assert all(row["status"] == "failed" for row in build_report(forged, matrix, files, "b" * 64, coefficients)["cases"])
        checks += 1
    for kind in ("source", "numeric"):
        def invalid_return(t, p):
            value = fake(t, p)
            if kind == "source":
                value["source"]["implementation_sha256"] = "c" * 64
            else:
                value["total"]["h_kJ_kg"] = "NaN"
            return value
        retained = build_report(invalid_return, matrix, files, "b" * 64, coefficients)
        assert len(retained["cases"]) == 9
        assert all(row["status"] == "failed" and row["output"] == invalid_return(**{
            "t": row["input"]["temperature_K"], "p": row["input"]["pressure_MPa"]}) for row in retained["cases"])
        validate_first_report(retained, {"freeze_sha256": "b" * 64, "frozen_files": files}, coefficients)
        assert serialize_report(retained)
        checks += 1
    try:
        serialize_report(good, maximum=10)
    except ValueError:
        checks += 1
    else:
        raise AssertionError("oversized report accepted")
    for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":1e999}'):
        try:
            strict_json(raw)
        except ValueError:
            checks += 1
        else:
            raise AssertionError("invalid JSON accepted")
    authored_raw = {name: b"authored fixture only\n" for name in FROZEN_FILES}
    manifest = {"schema_id": "en02/water-nonideality-freeze/1.0.0", "protocol_id": PROTOCOL_ID,
                "frozen_files": {name: sha(data) for name, data in authored_raw.items()},
                "frozen_file_bytes": {name: len(data) for name, data in authored_raw.items()},
                "created_at_utc": "2026-01-01T00:00:00+00:00"}
    validate_manifest(manifest, authored_raw, sha(authored_raw["study.py"]))
    checks += 1
    for mutate in (lambda x: x["frozen_files"].pop("study.py"),
                   lambda x: x["frozen_files"].update({"../escape": "a" * 64}),
                   lambda x: x["frozen_files"].update({"study.py": "a" * 64}),
                   lambda x: x["frozen_file_bytes"].update({"study.py": 1})):
        altered = deepcopy(manifest)
        mutate(altered)
        try:
            validate_manifest(altered, authored_raw, sha(authored_raw["study.py"]))
        except ValueError:
            checks += 1
        else:
            raise AssertionError("forged source freeze accepted")
    bindings = {"freeze_sha256": "b" * 64, "frozen_files": files}
    valid_claim = {**bindings, "status": "started", "created_at_utc": "2026-01-01T00:00:00+00:00"}
    validate_claim(valid_claim, bindings)
    validate_first_report(good, bindings, coefficients)
    checks += 1
    for altered in ({**valid_claim, "freeze_sha256": "c" * 64}, {**valid_claim, "status": "complete"}):
        try:
            validate_claim(altered, bindings)
        except ValueError:
            checks += 1
        else:
            raise AssertionError("forged claim accepted")
    for altered in ({**good, "case_count": 8}, {**good, "schema_id": "forged"}):
        try:
            validate_first_report(altered, bindings, coefficients)
        except ValueError:
            checks += 1
        else:
            raise AssertionError("forged first report accepted")
    with tempfile.TemporaryDirectory(prefix="water-driver-authored-") as directory:
        base = Path(directory).resolve()
        bindings = {"freeze_sha256": "a" * 64}
        def contender(_):
            try:
                acquire_claim(base, bindings)
                return "claimed"
            except FileExistsError:
                return "refused"
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(contender, range(2))) == ["claimed", "refused"]
        original = (base / "results/capture-claim.json").read_bytes()
        assert strict_json(original)["freeze_sha256"] == bindings["freeze_sha256"]
        assert contender(3) == "refused" and (base / "results/capture-claim.json").read_bytes() == original
        checks += 1
        (base / "regular").write_bytes(b"authored")
        (base / "alias").symlink_to(base / "regular")
        for name in ("../escape", "alias"):
            try:
                confined_file(base, name)
            except ValueError:
                checks += 1
            else:
                raise AssertionError("unconfined file accepted")
        def forbidden(*args):
            raise AssertionError("diagnostic-only replay reached primary loader")
        (base / "results/capture-failure.json").write_bytes(b'{}\n')
        prepared = ({"frozen_files": files}, {name: b"{}" for name in INPUT_FILES}, {"coefficients.json": coefficients})
        with patch.dict(globals(), {"verified_sources": lambda *args: prepared}):
            try:
                run("replay", "b" * 64, base, loader=forbidden)
            except ValueError:
                checks += 1
            else:
                raise AssertionError("unknown failed attempt restarted")
    return {"status": "PASS_AUTHORED_MOCK_ONLY", "checks": checks, "registered_model_calls": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.self_test:
            require(args.action is None and args.freeze_sha256 is None, "mock self-test takes no source seal")
            value, exit_code = self_test(), 0
        elif args.action == "seal":
            require(args.freeze_sha256 is None, "seal has no preexisting freeze digest")
            value, exit_code = seal(), 0
        else:
            require(args.action in {"capture", "replay"}, "explicit seal/capture/replay action required")
            value, exit_code = run(args.action, args.freeze_sha256)
        print(json.dumps(value, sort_keys=True, allow_nan=False))
        return exit_code
    except Exception as exc:
        print(json.dumps({"status": "REFUSED_OR_RETAINED_FAILURE", "error": {"class": type(exc).__name__, "reason": str(exc)}},
                         sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
