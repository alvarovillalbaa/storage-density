"""Rebuild the shape certificate for every shift in the captured gain study."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import accumulate, pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.with_name("hakadi-pulse-gain-v1")))
from run_gain import bind, claim, digest, encoded, load, prior, require
from run_gain import FREEZE as UPSTREAM_FREEZE, OUT as UPSTREAM_OUT
from audit_pulse import SCALE, TICK_CHARGE, extrema, linear

PARENT_FREEZE = "71b69684707022ccdd6ce3cfbf01b7151b73bd547e577bb9de45bc50ad8ce21a"
PARENT_STUDY = "c165d99cf35201817b397598f530f19be4f8bae088310676e75902b3a0db8a25"
STUDY = "en02/hakadi-pulse-gain-shape/1.1.0"
MAX_DEPTH = 8
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def certificate(grids, lo, hi):
    volts, pulse = [], []
    for q, x, dv, di, ratio in grids:
        volts.append(extrema((x, dv), q + lo, q + hi))
        low, high = extrema((x, di), q + lo, q + hi)
        pulse.append((ratio * low, ratio * high))
    max_floor, min_ceiling = max(a for a, _ in volts), min(b for _, b in volts)
    possible_max = [i for i, (_, high) in enumerate(volts) if high >= max_floor]
    possible_min = [i for i, (low, _) in enumerate(volts) if low <= min_ceiling]
    slope = (min(pulse[j][0] for j in possible_min) - max(pulse[i][1] for i in possible_max)) / 2
    return {"shift_Ah": [lo, hi], "possible_maximum_indices": possible_max, "possible_minimum_indices": possible_min,
            "added_residual_V_per_unit_gain_lower": slope}


def evaluate(plan, context, previous, captured, marker):
    _, _, source, roles = context
    raw = prior.points(source, roles)
    traces = {}
    for role in roles:
        rows = raw[role["name"]]
        charge = accumulate(((b - a) * (i + j) for (a, _, i), (b, _, j) in pairwise(rows)), initial=0)
        traces[role["cell"], role["label_rate_C"]] = (
            [Q(q, TICK_CHARGE) for q in charge], [Q(v, SCALE) for _, v, _ in rows], [Q(i, SCALE) for _, _, i in rows])
    radius = Q(plan["shared_shift_radius_Ah"])
    target = Q(plan["comparison_residual_V"])
    cards = {}
    for cell in plan["cell_ids"]:
        a, b = traces[cell, 1], traces[cell, 2]
        old = previous["cells"][str(cell)]["transfer"]
        differences = []
        for q in map(Q, plan["charge_anchors_Ah"]):
            low, high = q - radius, q + radius
            coords = {low, high}
            for x, _, _ in (a, b):
                require(x[0] <= low < high <= x[-1], "complete raw trace support")
                coords.update(x[bisect_right(x, low):bisect_left(x, high)])
            xs = sorted(coords)
            dv = [linear(a[0], a[1], k) - linear(b[0], b[1], k) for k in xs]
            di = [linear(b[0], b[2], k) - linear(a[0], a[2], k) for k in xs]
            differences.append((q, xs, dv, di))
        for window, fit in captured["cells"][str(cell)].items():
            ratios = old[f"recorded:{window}"]["anchor_response_ohm"]
            require(fit["anchor_response_ohm"] == ratios and all(Q(x) > 0 for x in ratios), "same positive pulse interpolants")
            grids = [(*row, Q(r)) for row, r in zip(differences, ratios, strict=True)]
            pending = [(*map(Q, proof["shift_Ah"]), 0) for proof in reversed(fit["shift_cover"])]
            proofs = []
            while pending:
                lo, hi, depth = pending.pop()
                proof = certificate(grids, lo, hi)
                if proof["added_residual_V_per_unit_gain_lower"] > 0 or depth == MAX_DEPTH:
                    proofs.append(proof)
                else:
                    middle = (lo + hi) / 2
                    pending.extend(((middle, hi, depth + 1), (lo, middle, depth + 1)))
            edges = [tuple(p["shift_Ah"]) for p in proofs]
            require(edges[0][0] == -radius and edges[-1][1] == radius
                    and all(p[0] < p[1] for p in edges)
                    and all(p[1] == q[0] for p, q in pairwise(edges)), "complete ordered shift proof")
            slope = min(p["added_residual_V_per_unit_gain_lower"] for p in proofs)
            base_lower = Q(fit["minimum_residual_V"][0])
            cap = (target - base_lower) / slope if slope > 0 and base_lower <= target else None
            cards[f"{cell}:{window}"] = {"intervals": proofs, "minimum_slope_V": slope,
                                        "zero_gain_unique_at_each_shift": slope > 0,
                                        "gain_upper_bound_at_target": cap}
    return marker | {"cases": cards}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, context, previous, upstream = bind()
    require(digest(UPSTREAM_FREEZE) == PARENT_FREEZE and load(UPSTREAM_FREEZE) == upstream
            and digest(UPSTREAM_OUT / "study.json") == PARENT_STUDY, "pinned first gain capture")
    captured = load(UPSTREAM_OUT / "study.json")
    freeze = {"study": STUDY, "parent_freeze_sha256": PARENT_FREEZE, "parent_study_sha256": PARENT_STUDY,
              "maximum_interval_split_depth": MAX_DEPTH,
              "files_sha256": {p: digest(HERE / p) for p in ("README.md", "run_shape.py")}}
    if args.action == "seal":
        require(not OUT.exists(), "fresh shape study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned shift shape proof")
    marker = {"study": STUDY, "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, context, previous, captured, marker))
    else:
        require(load(first) == marker and digest(result) == args.study_sha256, "pinned first shape proof")
        require(result.read_bytes() == encoded(evaluate(plan, context, previous, captured, marker)),
                "byte-identical shape replay")
    print(digest(result))


if __name__ == "__main__":
    main()
