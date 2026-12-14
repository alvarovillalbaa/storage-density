"""Rebuild raster bounds by row and enumerate every count-step endpoint."""

import argparse
from fractions import Fraction
from gzip import open as gzip_open
from itertools import product
import json

from alarm import HERE, admit_freeze, bind
from audit_core import coordinate_scan
from run_core import digest, encode, read, require


def reconstruct(base):
    path = HERE.parent / "figure17.ppm.gz"
    with gzip_open(path, "rb") as file:
        require(file.readline() == b"P6\n", "RGB portable pixmap")
        width, height = map(int, file.readline().split())
        require(file.readline() == b"255\n", "8-bit channel maximum")
        raster = file.read()
    require(len(raster) == 3 * width * height, "complete raster")
    radius, pad = base["horizontal_radius_px"], base["vertical_padding_px"]
    cells = {}
    for panel in base["panels"]:
        decoded = coordinate_scan(raster, width, panel, base)
        limits = list(product(panel["forty_C_y"], panel["twenty_five_C_y"]))
        rows = {}
        for x in range(base["cycle_edges_x"][0], base["cycle_edges_x"][-1]):
            around = range(x - radius, x + radius + 1)
            if any(key not in scan for scan in decoded for key in around):
                continue
            bounds = []
            for scan in decoded:
                marks = set().union(*(scan[key] for key in around))
                coldest, warmest = max(marks) + pad, min(marks) - pad
                lower = min(25 + Fraction(15 * (bottom - coldest), bottom - top) for top, bottom in limits)
                upper = max(25 + Fraction(15 * (bottom - warmest), bottom - top) for top, bottom in limits)
                bounds.append((lower, upper))
            rows[panel["cell"], x] = bounds
        cells[panel["cell"]] = rows
    cells["pooled"] = {key: value for rows in cells.values() for key, value in rows.items()}
    return cells


def audit_arm(rows, uncertainty, reference, saved):
    hot = {}
    cool = {}
    for (cell, x), ((c0, c1), (s0, s1)) in rows.items():
        c0, c1 = c0 - uncertainty, c1 + uncertainty
        if c0 <= reference <= c1:
            continue
        witness = {"cell": cell, "x": x, "core_C": (c0, c1),
                   "surface_C": (s0 - uncertainty, s1 + uncertainty)}
        group = hot if reference < c0 else cool
        group[cell, x] = witness
    hot_bands = [row["surface_C"] for row in hot.values()]
    cool_bands = [row["surface_C"] for row in cool.values()]
    boundaries = sorted({endpoint for band in hot_bands + cool_bands for endpoint in band})

    def count_at(t):
        return [
            sum(t <= band[0] for band in hot_bands),
            sum(t <= band[1] for band in hot_bands),
            sum(t <= band[0] for band in cool_bands),
            sum(t <= band[1] for band in cool_bands),
        ]

    restored_steps = [[str(t), count_at(t)] for t in boundaries] + [[None, [0, 0, 0, 0]]]
    observed = saved.copy()
    require(observed.pop("right_closed_steps") == restored_steps, "complete right-closed count profiles")
    expected = {
        "legible_columns": len(rows),
        "hot_columns": len(hot),
        "cool_columns": len(cool),
        "unresolved_columns": len(rows) - len(hot) - len(cool),
        "equal_threshold_counts": count_at(reference),
        "minimum_definitely_wrong_columns": min(
            len(hot) - counts[1] + counts[2] for _, counts in restored_steps
        ),
        "complete_hot_detection": None,
        "cool_silence_requires_above_C": None,
        "guaranteed_separation_threshold_C_open_closed": None,
        "hot_cool_inversion": None,
    }
    min_hot = min((lo for lo, _ in hot_bands), default=None)
    max_cool = max((hi for _, hi in cool_bands), default=None)
    if min_hot is not None:
        expected["complete_hot_detection"] = {"highest_threshold_C": min_hot, "counts": count_at(min_hot)}
    if max_cool is not None:
        expected["cool_silence_requires_above_C"] = max_cool
    if hot and cool:
        if min_hot > max_cool:
            expected["guaranteed_separation_threshold_C_open_closed"] = [max_cool, min_hot]
        inversion = observed["hot_cool_inversion"]
        hot_key = inversion["hot"]["cell"], inversion["hot"]["x"]
        cool_key = inversion["cool"]["cell"], inversion["cool"]["x"]
        hi = min(hi for _, hi in hot_bands)
        lo = max(lo for lo, _ in cool_bands)
        require(hot[hot_key]["surface_C"][1] == hi and cool[cool_key]["surface_C"][0] == lo,
                "extremal opposite core roles")
        expected["hot_cool_inversion"] = {
            "minimum_cool_minus_hot_surface_K": lo - hi,
            "rules_out_separation_even_with_favorable_readings": lo >= hi,
            "hot": hot[hot_key], "cool": cool[cool_key],
        }
    require(observed == json.loads(encode(expected)), "direct alarm summary and inversion witness")
    return len(restored_steps)


def audit(base, plan, study, pin):
    require(study["study"] == plan["study"] and study["freeze_sha256"] == pin, "same study and freeze")
    require(study["count_fields"] == ["hot_guaranteed", "hot_possible", "cool_guaranteed", "cool_possible"],
            "same alarm count fields")
    cells = reconstruct(base)
    steps = 0
    arms = 0
    for error, arms_by_reference in study["added_error_K_then_core_reference_C"].items():
        require(set(arms_by_reference) == set(plan["core_reference_C"]), "all registered core references")
        for t, cohorts in arms_by_reference.items():
            require(set(cohorts) == set(plan["cohorts"]), "all registered cohorts")
            for cell, counts in cohorts.items():
                steps += audit_arm(cells[cell], Fraction(error), Fraction(t), counts)
                arms += 1
    require(set(study["added_error_K_then_core_reference_C"]) == set(base["reading_error_K"]),
            "all registered uncertainty levels")
    return {"status": "PASS", "cohort_arms": arms, "right_closed_steps_verified": steps,
            "independent_jointly_legible_columns": len(cells["pooled"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    base, plan, _, record = bind()
    marker = admit_freeze(args.freeze_sha256, record)
    folder = HERE / "results"
    require(read(folder / "first-attempt.json") == marker, "original attempt")
    path = folder / "study.json"
    require(digest(path) == args.study_sha256, "pinned study outcome")
    result = audit(base, plan, read(path), args.freeze_sha256)
    print(encode(result | {"study_sha256": args.study_sha256}).decode(), end="")
