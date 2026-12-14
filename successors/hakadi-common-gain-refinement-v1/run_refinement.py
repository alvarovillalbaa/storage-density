"""Refine exact-separate and shared pulse-gain bounds on frozen Hakadi traces."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMMON = HERE.with_name("hakadi-common-pulse-gain-v1")
OWNER = HERE.parents[1]
sys.path.insert(0, str(COMMON))
import run_common as common
from audit_common import rectangle
from run_common import CHARGE, claim, digest, encoded, load, parent, require

RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-common-pulse-gain-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_refinement.py", "audit_refinement.py")


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["previous_receipt_sha256"], "pinned common receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
            and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified predecessor inputs")
    study = COMMON / "results/study.json"
    require(digest(study) == receipt["study_sha256"]
            and digest(COMMON / "freeze.json") == receipt["freeze_sha256"], "pinned common cover")
    _, affine, context, source, prior_method = common.bind()
    require(load(COMMON / "freeze.json") == prior_method, "same frozen common method")
    method = {"study": plan["study"], "previous_receipt_sha256": plan["previous_receipt_sha256"],
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, affine, context, source, load(study), method


def correlated_line(grids, anchors, interval, key, weights):
    a, b = [s*CHARGE for s in interval]
    terms = [(anchors[i]*CHARGE, *grids[i], w) for i, w in zip(key[:3], weights, strict=True)]
    shifts = {a, b}
    for q, volt, _, _ in terms:
        shifts.update(x-q for x in volt.x[bisect_right(volt.x, q+a):bisect_left(volt.x, q+b)])
    intercept = min(sum(w*v.at(q+s) for q, v, _, w in terms) for s in shifts)
    slope = min(-sum(w*p.at(q+s) for q, _, p, w in terms) for s in shifts)
    return slope, intercept


def optimize(plan, anchors, grids, initial, seed, baselines, width, budget):
    triples = tuple(parent.contrasts(anchors))
    weights = dict(triples)
    narrow = Q(plan["maximum_contrast_interval_Ah"])
    leaves = []

    @lru_cache(maxsize=256)
    def local(index, low, high):
        ranges = [(v.interval((q+low)*CHARGE, (q+high)*CHARGE),
                   p.interval((q+low)*CHARGE, (q+high)*CHARGE))
                  for q, (v, p) in zip(anchors, grids[index], strict=True)]
        volts, pulse = tuple(zip(*ranges, strict=True))
        return volts, pulse, tuple(parent.lower_lines(volts, pulse, triples))

    @lru_cache(maxsize=512)
    def tightened(index, interval, key):
        return correlated_line(grids[index], anchors, interval, key, weights[key])

    def envelope(box, references):
        lines = {(0,): (Q(0), Q(0))}
        for i, (low, high) in enumerate(box):
            lines.update({(i+1, *k): (m, b-references[i]) for m, b, k in local(i, low, high)[2]})
        return lines

    def solve(lines):
        return parent.minimum(((m, b, k) for k, (m, b) in lines.items()), None)

    def bound(path, box):
        references = [upper for _, upper in baselines]
        lines = envelope(box, references)
        used = set()
        lower, _, dual = solve(lines)
        for _ in range(plan["contrast_refinement_rounds"]):
            changed = False
            for k, _ in dual:
                if len(k) != 5 or k in used:
                    continue
                i = k[0]-1
                low, high = box[i]
                if high-low > narrow:
                    continue
                m, b = tightened(i, box[i], k[1:])
                lines[k] = m, b-references[i]
                used.add(k)
                changed = True
            if not changed:
                break
            lower, _, dual = solve(lines)
        proof = [(k, w, k in used) for k, w in dual]
        heappush(leaves, (lower, path, box, proof))

    def point(shifts):
        boxes = [(s, s) for s in shifts]
        score, gain, _ = solve(envelope(boxes, [lower for lower, _ in baselines]))
        witnesses = []
        for i, shift in enumerate(shifts):
            volts, pulse, lines = local(i, shift, shift)
            residual, _, _ = parent.minimum(lines, gain)
            witnesses.append(parent.attainable(shift, residual, gain, volts, pulse, anchors))
        return score, tuple(shifts), witnesses

    best = min((point(shifts) for shifts in seed), key=lambda x: x[:2])
    for path, box in initial:
        bound(path, box)
    for _ in range(budget):
        if best[0]-leaves[0][0] <= width:
            break
        _, path, box, _ = heappop(leaves)
        axis = len(path) % len(box)
        low, high = box[axis]
        mid = (low+high)/2
        for side, interval in enumerate(((low, mid), (mid, high))):
            child = box[:axis] + (interval,) + box[axis+1:]
            candidate = point([(a+b)/2 for a, b in child])
            if candidate[:2] < best[:2]:
                best = candidate
            bound(path+str(side), child)
    limits = leaves[0][0], best[0]
    require(0 <= limits[0] <= limits[1], "ordered exact optimum enclosure")
    local.cache_clear()
    tightened.cache_clear()
    return {"minimum_V": limits, "width_target_met": limits[1]-limits[0] <= width,
            "witnesses": best[2],
            "cover": [{"path": path, "shifts_Ah": box, "lower_V": val, "dual": dual}
                      for val, path, box, dual in sorted(leaves, key=lambda x: x[1])]}


def evaluate(plan, affine, context, source, archived, marker):
    anchors = list(map(Q, affine["anchors_Ah"]))
    radius = Q(affine["shared_shift_radius_Ah"])
    grids = common.models(affine, context, source, anchors)
    cells = affine["cells"]
    windows = {}
    for window in affine["response_windows"]:
        separate = {}
        for cell in cells:
            prior = source["cells"][str(cell)]["windows"][window]["free_nonnegative"]
            initial = [(f"{i}/", (tuple(map(Q, leaf["shift_Ah"])),))
                       for i, leaf in enumerate(prior["cover"])]
            separate[str(cell)] = optimize(
                plan, anchors, [grids[cell, window]], initial, [(Q(prior["witness"]["shift_Ah"]),)],
                [(Q(0), Q(0))], Q(plan["separate_width_V"]), plan["maximum_additional_separate_splits"])
        prior = archived["windows"][window]
        initial = [(leaf["path"], tuple(rectangle(leaf["path"], radius))) for leaf in prior["cover"]]
        seeds = [[Q(prior["witnesses"][str(cell)]["shift_Ah"]) for cell in cells],
                 [separate[str(cell)]["witnesses"][0]["shift_Ah"] for cell in cells]]
        shared = optimize(plan, anchors, [grids[cell, window] for cell in cells],
                          initial, seeds, [separate[str(cell)]["minimum_V"] for cell in cells],
                          Q(plan["shared_width_V"]), plan["maximum_additional_shared_splits"])
        windows[window] = {"separate": separate, "shared": shared}
        print(f"Finished {window}", file=sys.stderr, flush=True)
    return marker | {"windows": windows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, source, archived, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh refinement")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned refinement method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, affine, context, source, archived, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first refinement result")
    if args.action == "replay":
        require(result.read_bytes() == encoded(evaluate(plan, affine, context, source, archived, marker)),
                "byte-identical refinement replay")
        print(args.study_sha256)
    else:
        from audit_refinement import audit
        checked = audit(plan, affine, context, source, archived, load(result), marker)
        sys.stdout.buffer.write(encoded(checked | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
