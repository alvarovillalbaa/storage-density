"""Freeze and replay a temperature-augmented affine-current fit."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("m50-affine-current-envelope-v1")
sys.path.insert(0, str(PREVIOUS))
import run_envelope as parent
from run_envelope import claim, digest, encode, load, require
from voltage_profile import Profile
from temperature import COVARIATES, constraints, fit, union

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "temperature.py", "run_temperature.py", "audit_temperature.py",
          "tests/test_temperature.py")
RECEIPT = OWNER / "docs/results/2026/11-28/m50-affine-current-envelope-verification.json"
SUPPORTS = ("full", "until_3V")


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned affine-current receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["sha256"].items()),
            "same affine-current method and results")
    _, old, source, inherited = parent.bind()
    target = (PREVIOUS / "results/study.json").relative_to(OWNER).as_posix()
    pin = receipt["sha256"][target]
    saved = parent.recorded(parent.admit(inherited, receipt["sha256"][(PREVIOUS / "freeze.json").relative_to(OWNER).as_posix()]), pin)
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": pin, "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return plan, old, source, saved, freeze


def thermal_profiles(old, source, previous, cutoff):
    source_manifest, _, original = source
    rate_study = parent.parent
    sys.path.insert(0, str(rate_study.PARSER))
    try:
        reader = runpy.run_path(str(rate_study.PARSER / "run.py"))
    finally:
        sys.path.pop(0)
    header = runpy.run_path(str(rate_study.SOURCE / "chen.py"))["HEADER"]
    curve = runpy.run_path(str(rate_study.THROUGHPUT / "work.py"))["curve"]
    details = {(r["cell"], Q(r["current_A"])): r for r in previous["source_traces"]}
    data, contact = {}, {}
    for spec in source_manifest["files"]:
        name = Path(spec["filename"]).stem.removeprefix("LGM50_cell")
        rows = reader["records"](spec, header)
        data[name], contact[name] = {}, {}
        for rate, step in old["step_by_ampere"].items():
            current = Q(rate)
            active = reader["checked_stage"](rows[step], ("D",), "133", original["metrology"])
            parts = curve(active)
            axis = (Q(0), *(item.hi for item in parts))
            existing = details[name, current]
            require(len(parts) == existing["intervals"] and axis[-1] == Q(existing["Ah"])
                    and active[-1].test_s - active[0].test_s == Q(existing["elapsed_s"]), "unchanged charge and time")
            voltage, temperature, chamber = (Profile(axis, tuple(getattr(r, field) for r in active))
                                             for field in ("volts", "cell_c", "chamber_c"))
            status, bound = voltage.crossing(cutoff)
            require(status == "crossed" and bound > 0, "first 3 V contact of all discharges")
            data[name][current] = voltage, temperature, chamber
            contact[name][rate] = bound
    require(len(data) == 3 and sum(map(len, data.values())) == 12, "full thermometry roster")
    return data, contact


def points(profiles, cutoff, from_end, restricted):
    totals = [v.charge[-1] for v, *_ in profiles]
    limits = Q(0), min(totals)
    if restricted:
        if from_end:
            limits = max(total - cut for total, cut in zip(totals, cutoff, strict=True)), limits[1]
        else:
            limits = Q(0), min(cutoff)
    lo, hi = limits
    require(0 <= lo < hi <= min(totals), "within all four supports")
    axes = [(total - q for q in p[0].charge) if from_end else p[0].charge
            for total, p in zip(totals, profiles, strict=True)]
    grid = sorted({lo, hi} | {q for axis in axes for q in axis if lo < q < hi})
    output = []
    for q in grid:
        curves = [tuple(p.at(total - q if from_end else q) for p in triple)
                  for total, triple in zip(totals, profiles, strict=True)]
        v, t, chamber = zip(*curves, strict=True)
        output.append((q, v, t, chamber))
    return output


def calculate(plan, old, source, previous, marker):
    traces, crossing = thermal_profiles(old, source, previous, Q(plan["cutoff_V"]))
    rates = tuple(map(Q, previous["nominal_rates_A"]))
    tags = list(old["step_by_ampere"])
    require(rates == tuple(map(Q, tags)), "unchanged nominal current order")
    box, target = Q(plan["diagnostic_coefficient_limit_V_per_K"]), Q(plan["target_error_V"])
    comparisons = {}
    for role in ("start", "end"):
        comparisons[role] = {}
        for support in SUPPORTS:
            summaries, matrices = {}, {}
            for name, spectra in traces.items():
                selected = points([spectra[r] for r in rates], [crossing[name][k] for k in tags],
                                  role == "end", support != "full")
                lines = constraints(selected, rates)
                matrices[name] = lines
                models = {key: fit(v, box, target) for key, v in lines.items()}
                bounds = [selected[0][0], selected[-1][0]]
                if support == "full":
                    earlier = previous["cells"][name][role]
                    require(len(selected) == earlier["knots"] and bounds == [0, Q(earlier["common_Ah"])]
                            and all(m["zero_coefficient_error_V"] == Q(earlier["variable_R_minimum_error_V"])
                                    for m in models.values()), "inherited full-window model and support parity")
                summaries[name] = {"coordinate_bounds_Ah": bounds, "knots": len(selected), "models": models}
            pooled = {key: fit(union(group[key] for group in matrices.values()), box, target) for key in COVARIATES}
            comparisons[role][support] = {"per_cell": summaries, "shared_coefficient": pooled}
    return {"study": marker["study"], "freeze_sha256": marker["freeze_sha256"], "nominal_rates_A": rates,
            "first_3V_contacts_Ah": crossing, "results": comparisons}


def admit(expected, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == expected, "externally pinned temperature-voltage method")
    return {"study": expected["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned temperature-voltage outcome")
    return load(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh temperature-voltage study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = calculate(*inputs, marker)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        require(path.read_bytes() == encode(result), "byte-identical temperature-voltage replay")
    print(digest(path))


if __name__ == "__main__":
    main()
