"""Bound the excess error from sharing one pulse gain between two specimens."""

import argparse
from fractions import Fraction as Q
from functools import cache
from heapq import heappop, heappush
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
AFFINE = HERE.with_name("hakadi-affine-pulse-v1")
OWNER = HERE.parents[1]
sys.path.insert(0, str(AFFINE))
import run_affine as parent
from run_affine import CHARGE, Range, claim, digest, difference_grid, encoded
from run_affine import load, prior, require, static_profile

RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-affine-pulse-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_common.py", "audit_common.py")


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["previous_receipt_sha256"], "pinned affine-fit receipt")
    receipt = load(RECEIPT)
    pins = receipt["files_sha256"]
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
            and all(digest(OWNER / p) == h for p, h in pins.items()), "verified prior inputs")
    source = AFFINE / "results/study.json"
    require(digest(source) == receipt["study_sha256"]
            and digest(AFFINE / "freeze.json") == receipt["freeze_sha256"], "pinned separate fits")
    affine, context, _, frozen = parent.bind()
    require(load(AFFINE / "freeze.json") == frozen and affine["cells"] == [1, 2], "same two specimens")
    method = {"study": plan["study"], "previous_receipt_sha256": plan["previous_receipt_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, affine, context, load(source), method


def models(affine, context, source, anchors):
    _, _, static, roles = context
    points = prior.points(static, roles)
    traces = {}
    for role in roles:
        charge, pairs = static_profile(points[role["name"]])
        volts, currents = zip(*pairs, strict=True)
        traces[role["cell"], role["label_rate_C"]] = charge, volts, currents
    radius = Q(affine["shared_shift_radius_Ah"])
    result = {}
    for cell in affine["cells"]:
        diffs = [difference_grid((traces[cell, 1], traces[cell, 2]),
                                 (q-radius)*CHARGE, (q+radius)*CHARGE) for q in anchors]
        for window, arms in source["cells"][str(cell)]["windows"].items():
            grids = []
            for (xs, pairs), ratio in zip(diffs, arms["anchor_response_ohm"], strict=True):
                bounds = xs[0], xs[-1]
                grids.append((Range((xs, pairs), Q(0), bounds),
                              Range((xs, [(0, i) for _, i in pairs]), Q(ratio), bounds)))
            result[cell, window] = grids
    return result


def fit(plan, affine, anchors, grids, previous):
    radius = Q(affine["shared_shift_radius_Ah"])
    target = Q(plan["width_target_V"])
    comparison = Q(affine["comparison_residual_V"])
    baselines = [tuple(map(Q, record["minimum_residual_V"])) for record in previous]
    triples = tuple(parent.contrasts(anchors))

    @cache
    def local(index, low, high):
        ranges = [(v.interval((q+low)*CHARGE, (q+high)*CHARGE),
                   p.interval((q+low)*CHARGE, (q+high)*CHARGE))
                  for q, (v, p) in zip(anchors, grids[index], strict=True)]
        volts, pulse = tuple(zip(*ranges, strict=True))
        lines = tuple(parent.lower_lines(volts, pulse, triples))
        return volts, pulse, lines

    def solve(box):
        parts = [local(i, *interval) for i, interval in enumerate(box)]
        lines = [(Q(0), Q(0), (0,))]
        for index, (_, _, cell_lines) in enumerate(parts):
            lines.extend((m, b-baselines[index][1], (index+1, *key)) for m, b, key in cell_lines)
        return parent.minimum(lines, None), parts

    def point(shifts):
        (score, gain, _), parts = solve([(q, q) for q in shifts])
        witnesses = []
        for shift, (volts, pulse, lines) in zip(shifts, parts, strict=True):
            residual, _, _ = parent.minimum(lines, gain)
            witnesses.append(parent.attainable(shift, residual, gain, volts, pulse, anchors))
        return score, tuple(shifts), witnesses

    separate_shifts = [Q(record["witness"]["shift_Ah"]) for record in previous]
    best = min(point((Q(0), Q(0))), point(separate_shifts), key=lambda candidate: candidate[:2])
    leaves = []

    def cover(path, box):
        (lower, gain, dual), _ = solve(box)
        heappush(leaves, (lower, path, box, gain, dual))

    cover("", ((-radius, radius), (-radius, radius)))
    for _ in range(plan["maximum_splits_per_window"]):
        if best[0]-leaves[0][0] <= target:
            break
        _, path, box, _, _ = heappop(leaves)
        index = len(path) % len(box)
        low, high = box[index]
        mid = (low+high)/2
        for side, interval in enumerate(((low, mid), (mid, high))):
            child = box[:index] + (interval,) + box[index+1:]
            candidate = point([(a+b)/2 for a, b in child])
            if candidate[:2] < best[:2]:
                best = candidate
            cover(path+str(side), child)

    lower, upper = leaves[0][0], best[0]
    residuals = [w["maximum_residual_V"] for w in best[2]]
    require(0 <= lower <= upper, "certified common-gain residual interval")
    regret_upper = max(Q(0), *(r-limits[0] for r, limits in zip(residuals, baselines, strict=True)))
    return {"minimum_extra_over_archived_fits_V": [lower, upper],
            "minimum_extra_over_exact_separate_optima_V": [lower, regret_upper],
            "archived_separate_bounds_V": baselines, "width_target_met": upper-lower <= target,
            "witness_clears_comparison_ceiling": max(residuals) <= comparison,
            "witnesses": dict(zip(map(str, affine["cells"]), best[2], strict=True)),
            "cover": [{"path": path, "lower_V": val, "relaxed_gain": gain, "dual": dual}
                      for val, path, _, gain, dual in sorted(leaves, key=lambda x: x[1])]}


def evaluate(plan, affine, context, source, marker):
    anchors = list(map(Q, affine["anchors_Ah"]))
    grids = models(affine, context, source, anchors)
    windows = {}
    for window in affine["response_windows"]:
        old = [source["cells"][str(cell)]["windows"][window]["free_nonnegative"] for cell in affine["cells"]]
        windows[window] = fit(plan, affine, anchors, [grids[cell, window] for cell in affine["cells"]], old)
    return marker | {"windows": windows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, source, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh common-gain study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned common-gain method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, affine, context, source, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first common-gain result")
    if args.action == "replay":
        require(result.read_bytes() == encoded(evaluate(plan, affine, context, source, marker)), "exact common-gain replay")
        print(args.study_sha256)
    else:
        from audit_common import audit
        checked = audit(plan, affine, context, source, load(result), marker)
        sys.stdout.buffer.write(encoded(checked | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
