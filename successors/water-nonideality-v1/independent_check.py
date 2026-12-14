"""Independent mass-specific IF97 check using physical Gibbs Taylor jets.

No primary/parent model import. Rational second-order physical-coordinate
algebra is distinct from the producer's analytic reduced-Gibbs derivatives.
IF97 reference values, not formation energies or device/storage performance.
"""

import argparse
from datetime import datetime, timezone
from decimal import Context, Decimal, DivisionByZero, Inexact, InvalidOperation, Overflow, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
SELF = Path(__file__).resolve()
LOADED_SHA256 = hashlib.sha256(SELF.read_bytes()).hexdigest()
COEFFICIENT_SHA256 = "0e5e2e4f9e1abc1ab3b2ad6f1124e2cd3e89f7e2416f524d6a748e7d999a01b2"
BENCHMARK_SHA256 = "782399e9866c4492ad1db2faa3b4818b31a6148a196b6462ba62d9a35728bd35"
PDF_SHA256 = "c92f887e989cbf074af1fa982083dc54195d57691eab4fbc950ef6098d4cf1f4"
TOLERANCE = Fraction("1e-55")
BOUNDARY_BAND_MPA = Fraction("1e-50")
CONTEXTS = {r: Context(prec=130, rounding=r, Emin=-999999, Emax=999999, capitals=1, clamp=0,
    flags=[], traps=[InvalidOperation, DivisionByZero, Overflow]) for r in (ROUND_HALF_EVEN, ROUND_FLOOR, ROUND_CEILING)}
TOKEN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
KEYS = ((0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2))
ZERO = Fraction(0)
ONE = Fraction(1)


def require(value, reason):
    if not value:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(canonical(value))


def number(value, limit=200):
    if isinstance(value, Fraction):
        return value
    require(isinstance(value, str) and len(value) <= 256 and TOKEN.fullmatch(value), "bounded finite decimal-string required")
    value = Decimal(value)
    require(value.is_finite() and (not value or abs(value.adjusted()) <= limit), "unsupported numerical range")
    return Fraction(value)


def text(value, rounding=ROUND_HALF_EVEN):
    value = Fraction(value)
    result = CONTEXTS[rounding].divide(Decimal(value.numerator), Decimal(value.denominator))
    return "0" if not result else str(result)


def sqrt(value):
    require(value >= 0, "negative square-root argument")
    return Fraction(CONTEXTS[ROUND_HALF_EVEN].sqrt(Decimal(text(value))))


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    result = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
    def finite(value):
        if isinstance(value, float):
            require(value not in (float("inf"), -float("inf")) and value == value, "nonfinite JSON number")
        elif isinstance(value, dict):
            for item in value.values():
                finite(item)
        elif isinstance(value, list):
            for item in value:
                finite(item)
    finite(result)
    return result


def guard():
    require(sha(SELF.read_bytes()) == LOADED_SHA256, "loaded independent implementation drift")


def source_data():
    guard()
    result = []
    for name, expected in (("coefficients.json", COEFFICIENT_SHA256), ("benchmarks.json", BENCHMARK_SHA256)):
        path = HERE / name
        require(path.is_file() and not path.is_symlink(), "regular pinned source file required")
        raw = path.read_bytes()
        require(len(raw) <= 64 * 1024 and sha(raw) == expected, "independently reviewed source transcription changed: " + name)
        result.append(strict_json(raw))
    card, benchmarks = result
    require(card["constants"] == {"R_kJ_kg_K": "0.461526", "temperature_scale_K": "540", "pressure_scale_MPa": "1"}, "IF97 reference constants differ")
    require([row["i"] for row in card["ideal"]] == list(range(1, 10))
            and [row["i"] for row in card["residual"]] == list(range(1, 44))
            and len(card["b23"]) == 3 and len(card["saturation"]) == 10, "complete stable-region coefficient tables required")
    return card, benchmarks


def const(value):
    return {(0, 0): Fraction(value)}


def variable(value, index):
    result = const(value)
    result[(1, 0) if index == 0 else (0, 1)] = ONE
    return result


def add(left, right):
    return {key: left.get(key, ZERO) + right.get(key, ZERO) for key in KEYS}


def scale(poly, value):
    return {key: coefficient * value for key, coefficient in poly.items()}


def multiply(left, right):
    result = {key: ZERO for key in KEYS}
    for (i, j), a in left.items():
        for (k, m), b in right.items():
            if i + j + k + m <= 2:
                result[(i + k, j + m)] += a * b
    return result


def reciprocal(poly):
    center = poly[(0, 0)]
    require(center != 0, "zero Taylor-jet denominator")
    remainder = add(poly, const(-center))
    return add(add(const(1 / center), scale(remainder, -1 / center ** 2)),
               scale(multiply(remainder, remainder), 1 / center ** 3))


def power(poly, exponent):
    require(type(exponent) is int, "integer Taylor exponent required")
    if exponent < 0:
        return power(reciprocal(poly), -exponent)
    answer = const(ONE)
    while exponent:
        if exponent % 2:
            answer = multiply(answer, poly)
        exponent //= 2
        if exponent:
            poly = multiply(poly, poly)
    return answer


def logarithm(poly):
    center = poly[(0, 0)]
    require(center > 0, "positive Taylor logarithm argument required")
    center_log = Fraction(CONTEXTS[ROUND_HALF_EVEN].ln(Decimal(text(center))))
    remainder = scale(add(poly, const(-center)), 1 / center)
    return add(add(const(center_log), remainder), scale(multiply(remainder, remainder), Fraction(-1, 2)))


def b23(temperature, card):
    require(Fraction("623.15") <= temperature <= Fraction("863.15"), "B23 temperature domain")
    a, b, c = map(number, card["b23"])
    return a + b * temperature + c * temperature ** 2


def saturation(temperature, card):
    require(Fraction("273.16") <= temperature <= Fraction("647.096"), "saturation temperature domain")
    n = [ZERO] + list(map(number, card["saturation"]))
    theta = temperature + n[9] / (temperature - n[10])
    a = theta ** 2 + n[1] * theta + n[2]
    b = n[3] * theta ** 2 + n[4] * theta + n[5]
    c = n[6] * theta ** 2 + n[7] * theta + n[8]
    return (2 * c / (-b + sqrt(b ** 2 - 4 * a * c))) ** 4


def domain(temperature, pressure, card):
    require(Fraction("273.16") <= temperature <= Fraction("1073.15") and ZERO < pressure <= 100,
            "outside supported stable Region2 temperature/global pressure domain")
    if temperature <= Fraction("623.15"):
        boundary, branch = saturation(temperature, card), "saturation"
    elif temperature <= Fraction("863.15"):
        boundary, branch = b23(temperature, card), "b23"
    else:
        return {"branch": "100MPa", "boundary_MPa": "100", "margin_MPa": text(100 - pressure)}
    require(abs(pressure - boundary) > BOUNDARY_BAND_MPA, "numerical-boundary unresolved")
    require(pressure < boundary, "outside stable Region2 vapor domain; no metastable substitution")
    return {"branch": branch, "boundary_MPa": text(boundary), "margin_MPa": text(boundary - pressure)}


def gibbs_jets(temperature, pressure_pa, card):
    t, p = variable(temperature, 0), variable(pressure_pa, 1)
    pi = scale(p, Fraction(1, 1000000))
    tau = scale(reciprocal(t), Fraction(540))
    ideal = logarithm(pi)
    for row in card["ideal"]:
        ideal = add(ideal, scale(power(tau, row["J"]), number(row["n"])))
    residual = const(ZERO)
    shifted = add(tau, const(Fraction(-1, 2)))
    for row in card["residual"]:
        term = multiply(power(pi, row["I"]), power(shifted, row["J"]))
        residual = add(residual, scale(term, number(row["n"])))
    return t, {"ideal": ideal, "residual": residual, "total": add(ideal, residual)}


def reference(temperature_K, pressure_MPa):
    """Only scalar Gibbs expressions are authored; generic jets differentiate."""
    card, _ = source_data()
    temperature, pressure = number(temperature_K), number(pressure_MPa)
    phase = domain(temperature, pressure, card)
    pressure_pa, gas_constant = pressure * 1000000, Fraction("461.526")
    t, gammas = gibbs_jets(temperature, pressure_pa, card)
    answer = {}
    for name, gamma in gammas.items():
        energy = scale(multiply(t, gamma), gas_constant)
        g, gt, gp = (energy.get(key, ZERO) for key in ((0, 0), (1, 0), (0, 1)))
        gtt, gtp, gpp = 2 * energy.get((2, 0), ZERO), energy.get((1, 1), ZERO), 2 * energy.get((0, 2), ZERO)
        gamma_t, gamma_p = gamma.get((1, 0), ZERO), gamma.get((0, 1), ZERO)
        derivatives = {"gamma": gamma[(0, 0)], "gamma_pi": 1000000 * gamma_p,
            "gamma_pipi": 1000000 ** 2 * 2 * gamma.get((0, 2), ZERO),
            "gamma_tau": -temperature ** 2 / 540 * gamma_t,
            "gamma_tautau": temperature ** 4 / 540 ** 2 * 2 * gamma.get((2, 0), ZERO) + 2 * temperature ** 3 / 540 ** 2 * gamma_t,
            "gamma_pitau": -1000000 * temperature ** 2 / 540 * gamma.get((1, 1), ZERO)}
        enthalpy, cp = g - temperature * gt, -temperature * gtt
        quantities = {"g_kJ_kg": g / 1000, "h_kJ_kg": enthalpy / 1000, "u_kJ_kg": (enthalpy - pressure_pa * gp) / 1000,
            "s_kJ_kg_K": -gt / 1000, "cp_kJ_kg_K": cp / 1000, "v_m3_kg": gp,
            "z": pressure_pa * gp / (gas_constant * temperature)}
        if name == "total":
            cv = cp + temperature * gtp ** 2 / gpp
            sound_squared = -gp ** 2 / (gpp - gtp ** 2 / gtt)
            require(gp > 0 and gpp < 0 and cp > 0 and cv > 0 and sound_squared > 0, "unstable/nonpositive thermodynamic state")
            quantities.update(cv_kJ_kg_K=cv / 1000, w_m_s=sqrt(sound_squared))
        answer[name] = {**{key: text(value) for key, value in quantities.items()},
                        "derivatives": {key: text(value) for key, value in derivatives.items()}}
    guard()
    return {"input": {"temperature_K": temperature_K, "pressure_MPa": pressure_MPa}, "phase_guard": phase,
            "properties": answer, "method": "exact_physical_Gibbs_second_order_Taylor_jets", "source_sha256": LOADED_SHA256}


class Audit:
    def __init__(self):
        self.comparisons = 0
        self.maximum_absolute_difference = ZERO

    def check(self, value, label):
        self.comparisons += 1
        if not value:
            raise AssertionError(label)

    def near(self, actual, expected, label):
        # Second pressure derivatives can scale as p^-2 at the admitted tiny
        # input limit. Output parsing must not impose the input exponent cap.
        actual, expected = number(actual, 1000), number(expected, 1000)
        difference = abs(actual - expected)
        self.maximum_absolute_difference = max(self.maximum_absolute_difference, difference)
        self.check(difference <= TOLERANCE + TOLERANCE * abs(expected), label)


def check_properties(actual, expected, audit):
    for part in ("ideal", "residual", "total"):
        audit.check(isinstance(actual.get(part), dict), "complete ideal/residual/total properties")
        values = {key: value for key, value in expected[part].items() if key != "derivatives"}
        audit.check(set(actual[part]) == set(values), "exact declared property keys " + part)
        for key, value in values.items():
            audit.near(actual[part][key], value, part + "/" + key)
    audit.check(isinstance(actual["derivatives"], dict) and set(actual["derivatives"]) == {"ideal", "residual"}, "exact derivative part set")
    for part in ("ideal", "residual"):
        values = expected[part]["derivatives"]
        audit.check(set(actual["derivatives"][part]) == set(values), "complete six reduced derivatives")
        for derivative, value in values.items():
            audit.near(actual["derivatives"][part][derivative], value, part + "/derivatives/" + derivative)


STATE_KEYS = {"schema_id", "temperature_K", "pressure_MPa", "ideal", "residual", "total", "derivatives", "source", "input_sha256",
              "precision", "specific_gas_constant_kJ_kg_K", "units", "reference_convention", "phase_scope", "physical_validation",
              "new_measurements", "control_authority", "limits"}
UNITS = {"pressure": "MPa", "temperature": "K", "energy": "kJ/kg", "entropy_heat_capacity": "kJ/(kg K)",
         "specific_volume": "m3/kg", "speed": "m/s", "z_and_reduced_derivatives": "dimensionless"}
REFERENCE_CONVENTION = "IF97 saturated-liquid triple-point u=s=0; its own ideal part and R. No Shomate/molar/formation-reference conversion."
PHASE_SCOPE = "Stable Region2 vapor interior; excluded1e-50MPa boundary band; no saturated/two-phase/metastable state."
LIMITS = ["Published EOS parameterization, not new empirical validation, uncertainty calibration, apparatus performance or mixture thermodynamics.",
          "Residual means departure from the same IF97 ideal part; it is not a correction silently applied to another reference convention.",
          "Decimal digits support numerical reproducibility, not measurement precision or a physical uncertainty bound."]


def check_state(output, request, expected_implementation, audit, expected=None):
    """Validate every numerical leaf and scientific metadata before acceptance."""
    card, _ = source_data()
    audit.check(isinstance(request, dict) and set(request) == {"temperature_K", "pressure_MPa"}, "exact state request fields")
    audit.check(isinstance(output, dict) and set(output) == STATE_KEYS, "exact state payload keys")
    audit.check(output["schema_id"] == "en02/water-nonideality-state/1.0.0", "state schema version")
    audit.check(output["temperature_K"] == request["temperature_K"] and output["pressure_MPa"] == request["pressure_MPa"], "state/input identity")
    audit.check(output["input_sha256"] == digest(request), "canonical complete state input pin")
    audit.check(output["source"] == {"dataset_id": card["dataset_id"], "coefficient_sha256": COEFFICIENT_SHA256,
                "implementation_sha256": expected_implementation, "source_url": card["source_url"]}, "pinned source/implementation/dataset")
    audit.check(type(output["precision"]) is int and output["precision"] == 70, "declared producer arithmetic precision")
    audit.check(output["specific_gas_constant_kJ_kg_K"] == "0.461526" and output["units"] == UNITS, "IF97 units and its own gas constant")
    audit.check(output["reference_convention"] == REFERENCE_CONVENTION and output["phase_scope"] == PHASE_SCOPE
                and output["limits"] == LIMITS, "scientific reference/phase/interpretation boundary")
    audit.check(output["physical_validation"] is False and type(output["new_measurements"]) is int
                and output["new_measurements"] == 0 and output["control_authority"] == "none", "no empirical validation or operating authority")
    if expected is None:
        expected = reference(request["temperature_K"], request["pressure_MPa"])
    check_properties(output, expected["properties"], audit)
    return expected


def fixture_payload(request, implementation, expected):
    """Authored metadata carrier for negative tests, not a primary model call."""
    card, _ = source_data()
    return {"schema_id": "en02/water-nonideality-state/1.0.0", **request,
        **{part: {key: value for key, value in expected["properties"][part].items() if key != "derivatives"} for part in ("ideal", "residual", "total")},
        "derivatives": {part: expected["properties"][part]["derivatives"] for part in ("ideal", "residual")},
        "source": {"dataset_id": card["dataset_id"], "coefficient_sha256": COEFFICIENT_SHA256,
                   "implementation_sha256": implementation, "source_url": card["source_url"]},
        "input_sha256": digest(request), "precision": 70, "specific_gas_constant_kJ_kg_K": "0.461526", "units": dict(UNITS),
        "reference_convention": REFERENCE_CONVENTION, "phase_scope": PHASE_SCOPE, "limits": list(LIMITS),
        "physical_validation": False, "new_measurements": 0, "control_authority": "none"}


def official_checks():
    card, benchmarks = source_data()
    check = Audit()
    for row in benchmarks["states"]:
        result = reference(row["temperature_K"], row["pressure_MPa"])["properties"]["total"]
        for name, (center, half_place) in row["properties"].items():
            check.check(abs(number(result[name]) - number(center)) <= number(half_place), "official Table15 rounded interval " + name)
    for row in benchmarks["saturation"]:
        actual = saturation(number(row["temperature_K"]), card)
        check.check(abs(actual - number(row["pressure_MPa"])) <= number(row["half_last_place_MPa"]), "official Table35 rounded pressure")
    for row in benchmarks["b23"]:
        actual = b23(number(row["temperature_K"]), card)
        check.check(abs(actual - number(row["pressure_MPa"])) <= number(row["half_last_place_MPa"]), "official B23 rounded pressure")
    return check.comparisons


SCHEMA = "en02/water-nonideality/1.0.0"
PROTOCOL_ID = "en02-water-nonideality-v1"
FROZEN_FILES = ("README.md", "reference.md", "coefficients.json", "benchmarks.json", "matrix.json", "protocol.json", "source-contract.json",
                "sources/IF97-Rev.pdf", "thermodynamics.py", "tests/test_thermodynamics.py", "study.py", "independent_check.py")
INPUT_FILES = ("coefficients.json", "benchmarks.json", "matrix.json", "protocol.json", "source-contract.json")
MAX_BYTES = 2 * 1024 * 1024


def read_file(base, name, maximum=MAX_BYTES):
    require(isinstance(name, str) and name and "\\" not in name and not Path(name).is_absolute()
            and all(part not in {"", ".", ".."} for part in name.split("/")), "confined relative file required")
    current = base
    for part in name.split("/"):
        current = current / part
        require(not current.is_symlink(), "symlink input refused: " + name)
    require(current.is_file() and current.resolve().is_relative_to(base.resolve()), "regular confined file required: " + name)
    require(current.stat().st_size <= maximum, "input exceeds bounded bytes")
    raw = current.read_bytes()
    require(len(raw) <= maximum, "input grew beyond byte limit")
    return raw


def expected_cases():
    return [{"case_id": "T" + temperature + "-p" + pressure,
             "input": {"temperature_K": temperature, "pressure_MPa": pressure}}
            for temperature in ("500", "700", "1000") for pressure in ("0.01", "0.1", "1")]


def validate_slots(study, cases, check):
    check.check(type(study["case_count"]) is int and study["case_count"] == 9, "typed nine-case count")
    check.check(isinstance(study["cases"], list) and len(study["cases"]) == len(cases) == 9, "all nine attempted slots")
    check.check(all(isinstance(row, dict) and row.get("case_id") == expected["case_id"] and row.get("input") == expected["input"]
                    for row, expected in zip(study["cases"], cases)), "exact unique ordered state/input matrix")


def intake(freeze_sha256, study_sha256, source_root):
    guard()
    for expected in (freeze_sha256, study_sha256):
        require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected), "explicit external raw SHA256 required")
    owner = Path(source_root)
    require(owner.is_dir() and not owner.is_symlink(), "regular explicit owner repository root required")
    owner = owner.resolve()
    require((owner / "successors/water-nonideality-v1").resolve() == HERE
            and not (owner / "successors").is_symlink() and not (owner / "successors/water-nonideality-v1").is_symlink(), "owner/stage origin differs")
    freeze_raw = read_file(HERE, "freeze.json")
    require(sha(freeze_raw) == freeze_sha256, "external source freeze SHA differs")
    freeze = strict_json(freeze_raw)
    require(freeze["schema_id"] == "en02/water-nonideality-freeze/1.0.0" and freeze["protocol_id"] == PROTOCOL_ID
            and set(freeze["frozen_files"]) == set(freeze["frozen_file_bytes"]) == set(FROZEN_FILES), "exact twelve-file source freeze required")
    raw = {}
    for name in FROZEN_FILES:
        raw[name] = read_file(HERE, name)
        require(re.fullmatch(r"[0-9a-f]{64}", freeze["frozen_files"][name]) and sha(raw[name]) == freeze["frozen_files"][name]
                and type(freeze["frozen_file_bytes"][name]) is int and freeze["frozen_file_bytes"][name] == len(raw[name]),
                "frozen source/input raw bytes differ: " + name)
    require(sum(map(len, raw.values())) <= 4 * MAX_BYTES and freeze["frozen_files"]["independent_check.py"] == LOADED_SHA256,
            "loaded checker source/closure byte bound differs")
    require(sha(raw["coefficients.json"]) == COEFFICIENT_SHA256 and sha(raw["benchmarks.json"]) == BENCHMARK_SHA256
            and sha(raw["sources/IF97-Rev.pdf"]) == PDF_SHA256 and len(raw["sources/IF97-Rev.pdf"]) == 406950,
            "independently audited factual transcription/PDF differs")
    values = {name: strict_json(raw[name]) for name in INPUT_FILES}
    matrix, protocol, contract = (values[name] for name in ("matrix.json", "protocol.json", "source-contract.json"))
    cases = expected_cases()
    require(set(matrix) == {"schema_id", "case_count", "cases"} and matrix["schema_id"] == "en02/water-nonideality-matrix/1.0.0"
            and type(matrix["case_count"]) is int and matrix["case_count"] == 9 and matrix["cases"] == cases,
            "exact declared nine-state matrix differs")
    require(protocol["schema_id"] == SCHEMA and protocol["protocol_id"] == PROTOCOL_ID and protocol["matrix_file"] == "matrix.json"
            and type(protocol["scheduled_cases"]) is int and protocol["scheduled_cases"] == 9
            and protocol["numerical_tolerance"]["absolute"] == protocol["numerical_tolerance"]["relative"] == "1e-55"
            and protocol["bounds"]["primary_report_max_bytes"] == protocol["bounds"]["independent_report_max_bytes"] == MAX_BYTES,
            "registered protocol/tolerances/byte bounds differ")
    require(contract["schema_id"] == SCHEMA and contract["contract_id"] == "en02-water-nonideality-source-v1"
            and contract["frozen_files"] == list(FROZEN_FILES), "source contract identity/closure differs")
    source = contract["source"]
    require(source["path"] == "sources/IF97-Rev.pdf" and source["sha256"] == PDF_SHA256 and source["bytes"] == 406950,
            "published source role differs")
    transcription = contract["transcription"]
    require(transcription["coefficients_sha256"] == COEFFICIENT_SHA256 and transcription["benchmarks_sha256"] == BENCHMARK_SHA256
            and transcription["counts"] == {"ideal": 9, "residual": 43, "b23": 3, "saturation": 10,
                "official_property_cells": 18, "official_saturation_cells": 3, "official_b23_cells": 1}, "source factual rows/counts differ")
    prior = contract["previous_reference"]
    prior_pins = {"freeze": ("freeze.json", "76d8ffc88a7c5f430545ab65192a67ee38e3513abbd842d69417ac5fbca80fc2"),
                 "reference": ("reference.json", "b7572fcab0ab06146c669eac1f6fd7bdfbb74d172fc54546f2e048381052379e"),
                 "receipt": ("results/receipt.json", "bfcba605a938abad4f4a0142b18fcf5caad9def54d5f644fd7bed7af7aaf0f8c")}
    for role, (name, expected) in prior_pins.items():
        require(prior[role + "_path"] == "../gas-thermodynamics-v1/" + name and prior[role + "_sha256"] == expected
                and sha(read_file(HERE.parent, "gas-thermodynamics-v1/" + name)) == expected,
                "unchanged prior ideal-reference provenance differs: " + role)
    claim_raw = read_file(HERE, "results/capture-claim.json", 64 * 1024)
    claim = strict_json(claim_raw)
    input_pins = {name: sha(raw[name]) for name in INPUT_FILES}
    require(claim["schema_id"] == "en02/water-nonideality-claim/1.0.0" and claim["status"] == "started"
            and claim["freeze_sha256"] == freeze_sha256 and claim["frozen_files"] == freeze["frozen_files"]
            and claim["input_files_sha256"] == input_pins, "exclusive first claim/source/input binding differs")
    require(not (HERE / "results/capture-failure.json").exists(), "typed interrupted main failure cannot be promoted to full assessment")
    study_raw = read_file(HERE, "results/study.json")
    require(sha(study_raw) == study_sha256, "external first study raw digest differs")
    return strict_json(study_raw), {"freeze_sha256": freeze_sha256, "study_sha256": study_sha256,
        "frozen_files": freeze["frozen_files"], "input_files_sha256": input_pins, "primary_claim_sha256": sha(claim_raw),
        "cases": cases, "protocol": protocol}


def audit(study, inputs):
    guard()
    check = Audit()
    check.check(isinstance(study, dict) and set(study) == {"schema_id", "freeze_sha256", "frozen_files", "case_count", "cases"}, "exact study header keys")
    check.check(study["schema_id"] == SCHEMA and study["freeze_sha256"] == inputs["freeze_sha256"]
                and study["frozen_files"] == inputs["frozen_files"], "study source closure")
    validate_slots(study, inputs["cases"], check)
    records, references, errors = [], [], []
    for row in study["cases"]:
        record = {"case_id": row["case_id"], "input": row["input"], "primary_status": row.get("status")}
        try:
            check.check(row["status"] in ("ok", "failed"), "known retained primary status")
            if row["status"] == "failed":
                check.check(set(row) in ({"case_id", "input", "status", "error"}, {"case_id", "input", "status", "error", "output"})
                            and set(row["error"]) == {"class", "reason"}
                            and all(isinstance(row["error"][key], str) for key in ("class", "reason")), "retained typed primary failure")
                record.update(status="retained_primary_failure", error=row["error"], returned_output_retained="output" in row,
                              returned_output_sha256=digest(row["output"]) if "output" in row else None)
                errors.append({"case_id": row["case_id"], "error": row["error"]})
            else:
                check.check(set(row) == {"case_id", "input", "status", "output"}, "exact successful slot keys")
                expected = check_state(row["output"], row["input"], inputs["frozen_files"]["thermodynamics.py"], check)
                references.append({"case_id": row["case_id"], **expected})
                record["status"] = "verified"
        except Exception as exc:
            record.update(status="denied", error={"class": type(exc).__name__, "reason": str(exc)})
            errors.append({"case_id": row["case_id"], "error": record["error"]})
        records.append(record)
    official = official_checks()
    guard()
    return {"schema_id": "en02/water-nonideality-independent/1.0.0", "status": "PASS" if not errors else "RETAINED_FAILURES_OR_DENIALS",
        "freeze_sha256": inputs["freeze_sha256"], "study_raw_sha256": inputs["study_sha256"], "implementation_sha256": LOADED_SHA256,
        "frozen_files": inputs["frozen_files"], "input_files_sha256": inputs["input_files_sha256"], "primary_claim_sha256": inputs["primary_claim_sha256"],
        "case_count": 9, "case_audits": records, "references": references, "comparisons": check.comparisons,
        "maximum_absolute_numerical_difference": text(check.maximum_absolute_difference, ROUND_CEILING),
        "numerical_tolerance": {"absolute": "1e-55", "relative": "1e-55"}, "official_rounding_cells_checked": official,
        "errors": errors, "physical_validation": False, "new_measurements": 0, "control_authority": "none",
        "limits": "Numerical reconstruction/transcription checks only; same IF97 mass-specific reference. No molar/reference harmonization, reaction/device model, calibrated uncertainty or physical-validation claim."}


def _self_test_body():
    """Official external checks and authored algebra; never the nine-case matrix."""
    check = Audit()
    t, p = variable(Fraction(3), 0), variable(Fraction(5), 1)
    polynomial = add(add(scale(power(t, 2), Fraction(2)), scale(multiply(t, p), Fraction(7))), scale(power(p, 2), Fraction(11)))
    for key, expected in { (0, 0): 398, (1, 0): 47, (0, 1): 131, (2, 0): 2, (1, 1): 7, (0, 2): 11}.items():
        check.check(polynomial[key] == expected, "authored polynomial Taylor coefficient")
    inverse = reciprocal(t)
    check.check(inverse[(0, 0)] == Fraction(1, 3) and inverse[(1, 0)] == Fraction(-1, 9)
                and inverse[(2, 0)] == Fraction(1, 27), "authored reciprocal Taylor coefficients")
    log = logarithm(p)
    check.check(log[(0, 1)] == Fraction(1, 5) and log[(0, 2)] == Fraction(-1, 50), "authored logarithm Taylor derivatives")
    card, _ = source_data()
    for temperature, pressure in (("273.15", "0.001"), ("1073.151", "1"), ("700", "0"), ("700", "100.00001"), ("300", ".1"), ("650", "50")):
        try:
            domain(number(temperature), number(pressure), card)
        except ValueError:
            check.check(True, "source phase/domain refusal")
        else:
            check.check(False, "invalid Region2 state admitted")
    for temperature in (Fraction(300), Fraction(700)):
        pressure = saturation(temperature, card) if temperature == 300 else b23(temperature, card)
        try:
            domain(temperature, pressure, card)
        except ValueError as exc:
            check.check("numerical-boundary" in str(exc), "unsupported thin boundary band refused")
        else:
            check.check(False, "numerical boundary silently admitted")
    check.check(domain(Fraction(1000), Fraction(100), card)["branch"] == "100MPa", "exact constant100MPa bound accepted")
    for token in ("NaN", "Infinity", "0x1", "1e1000", True, None):
        try:
            number(token)
        except ValueError:
            check.check(True, "invalid numeric token refusal")
        else:
            check.check(False, "invalid numeric input admitted")
    request = {"temperature_K": "300", "pressure_MPa": "0.0035"}
    expected = reference(**request)
    carrier = fixture_payload(request, "a" * 64, expected)
    check_state(carrier, request, "a" * 64, check, expected)
    before = canonical(expected)
    with localcontext(Context(prec=2, Emin=-1, Emax=1, rounding=ROUND_FLOOR, traps=[Inexact])):
        hostile = reference(**request)
    check.check(canonical(hostile) == before, "caller precision/rounding/exponents/traps cannot change reference")
    mutations = {
        "residual_z_is_not_total_z": lambda value: value["residual"].update(z=text(number(value["residual"]["z"]) + 1)),
        "heat_capacity": lambda value: value["total"].update(cp_kJ_kg_K="1"),
        "coefficient_identity": lambda value: value["source"].update(coefficient_sha256="0" * 64),
        "unit": lambda value: value["units"].update(energy="J/kg"),
        "formation_reference": lambda value: value.update(reference_convention="formation enthalpy"),
        "boolean_measurement_count": lambda value: value.update(new_measurements=False),
        "extra_numeric_leaf": lambda value: value["total"].update(unregistered_property="1"),
        "missing_derivative": lambda value: value["derivatives"]["residual"].pop("gamma_pipi"),
    }
    for label, mutate in mutations.items():
        changed = json.loads(json.dumps(carrier))
        mutate(changed)
        try:
            check_state(changed, request, "a" * 64, Audit(), expected)
        except (AssertionError, ValueError):
            check.check(True, "forged payload refused: " + label)
        else:
            check.check(False, "forged payload accepted: " + label)
    descriptors = [{"case_id": "authored-slot-" + str(i), "input": {"fixture": str(i)}} for i in range(9)]
    shell = {"case_count": 9, "cases": json.loads(json.dumps(descriptors))}
    validate_slots(shell, descriptors, check)
    for mutation in ("missing_slot", "duplicate_slot", "boolean_count"):
        changed = json.loads(json.dumps(shell))
        if mutation == "missing_slot":
            changed["cases"].pop()
        elif mutation == "duplicate_slot":
            changed["cases"][-1] = changed["cases"][0]
        else:
            changed["case_count"] = True
        try:
            validate_slots(changed, descriptors, Audit())
        except AssertionError:
            check.check(True, "full denominator/type refusal")
        else:
            check.check(False, "incomplete/aliased denominator accepted")
    for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":1e999}'):
        try:
            strict_json(raw)
        except ValueError:
            check.check(True, "strict JSON refusal")
        else:
            check.check(False, "malformed JSON accepted")
    failed_rows = [{**descriptor, "status": "failed", "error": {"class": "ValueError", "reason": "authored retained refusal"}}
                   for descriptor in descriptors]
    failed_rows[0]["output"] = {"authored_invalid_return": True}
    inputs = {"cases": descriptors, "freeze_sha256": "f" * 64, "study_sha256": "b" * 64, "primary_claim_sha256": "c" * 64,
              "frozen_files": {"thermodynamics.py": "a" * 64}, "input_files_sha256": {}}
    failed_study = {"schema_id": SCHEMA, "freeze_sha256": inputs["freeze_sha256"], "frozen_files": inputs["frozen_files"],
                    "case_count": 9, "cases": failed_rows}
    retained = audit(failed_study, inputs)
    check.check(retained["status"] == "RETAINED_FAILURES_OR_DENIALS" and len(retained["case_audits"]) == 9
                and len(retained["errors"]) == 9 and not retained["references"], "all authored failures retained without numerical inference")
    check.check(retained["case_audits"][0]["returned_output_retained"] is True
                and retained["case_audits"][0]["returned_output_sha256"] == digest(failed_rows[0]["output"]), "invalid returned proposal retained as evidence")
    return {"status": "PASS", "authored_checks": check.comparisons, "official_rounded_cell_checks": official_checks(),
            "registered_cases_solved": 0, "method": "exact_physical_Gibbs_Taylor_jets"}


def self_test():
    """Record every reference argument and refuse the registered nine grid."""
    original, calls = reference, []
    scheduled = {(number(case["input"]["temperature_K"]), number(case["input"]["pressure_MPa"])) for case in expected_cases()}
    def official_only(temperature_K, pressure_MPa):
        require((number(temperature_K), number(pressure_MPa)) not in scheduled, "registered state forbidden in preseal self-test")
        calls.append({"temperature_K": temperature_K, "pressure_MPa": pressure_MPa})
        return original(temperature_K, pressure_MPa)
    globals()["reference"] = official_only
    try:
        result = _self_test_body()
    finally:
        globals()["reference"] = original
    result["reference_arguments"] = calls
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    parser.add_argument("--expected-report-sha256")
    parser.add_argument("--source-root", type=Path)
    args = parser.parse_args(argv)
    output = HERE / "results/independent.json"
    claim_path = HERE / "results/independent-claim.json"
    failure_path = HERE / "results/independent-failure.json"
    claimed = False
    try:
        if args.self_test:
            require(all(value is None for value in (args.freeze_sha256, args.study_sha256, args.expected_report_sha256, args.source_root)),
                    "official/authored self-test reads no registered inputs")
            print(json.dumps(self_test(), sort_keys=True))
            return 0
        require(args.source_root is not None, "explicit --source-root required")
        if args.capture:
            require(args.expected_report_sha256 is None and not any(path.exists() or path.is_symlink() for path in (output, claim_path, failure_path)),
                    "exclusive independent attempt/output/failure already exists")
        else:
            require(output.is_file() and not output.is_symlink() and not failure_path.exists(), "no complete first report; unknown failure cannot restart")
        study, inputs = intake(args.freeze_sha256, args.study_sha256, args.source_root)
        bindings = {"schema_id": "en02/water-nonideality-independent-claim/1.0.0", "implementation_sha256": LOADED_SHA256,
            "freeze_sha256": args.freeze_sha256, "study_raw_sha256": args.study_sha256, "primary_claim_sha256": inputs["primary_claim_sha256"]}
        if args.capture:
            with claim_path.open("xb") as stream:
                stream.write(canonical({**bindings, "status": "started", "created_at_utc": datetime.now(timezone.utc).isoformat()}) + b"\n")
            claimed = True
        else:
            claim = strict_json(read_file(HERE, "results/independent-claim.json", 64 * 1024))
            require(claim["status"] == "started" and all(claim.get(key) == value for key, value in bindings.items()), "independent first-attempt bindings differ")
        result = audit(study, inputs)
        raw = canonical(result) + b"\n"
        require(len(raw) <= MAX_BYTES, "full independent report exceeds two-MiB bound")
        guard()
        if args.capture:
            with output.open("xb") as stream:
                stream.write(raw)
        else:
            first = read_file(HERE, "results/independent.json")
            if args.expected_report_sha256 is not None:
                require(re.fullmatch(r"[0-9a-f]{64}", args.expected_report_sha256) and sha(first) == args.expected_report_sha256,
                        "external first independent raw report differs")
            require(first == raw, "independent replay differs from exact first bytes")
        print(json.dumps({"status": result["status"], "sha256": sha(raw), "bytes": len(raw), "cases": len(result["case_audits"]),
            "references": len(result["references"]), "comparisons": result["comparisons"], "errors": len(result["errors"])}, sort_keys=True))
        return 0 if result["status"] == "PASS" else 1
    except Exception as exc:
        failure = {"schema_id": "en02/water-nonideality-independent-failure/1.0.0", "status": "REFUSED_OR_RETAINED_FAILURE",
            "implementation_sha256": LOADED_SHA256, "freeze_sha256": args.freeze_sha256, "study_raw_sha256": args.study_sha256,
            "error": {"class": type(exc).__name__, "reason": str(exc)[:8192]}}
        if claimed:
            with failure_path.open("xb") as stream:
                stream.write(canonical(failure) + b"\n")
        print(json.dumps(failure, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
