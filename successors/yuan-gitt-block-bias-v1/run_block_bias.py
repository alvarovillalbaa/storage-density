"""Bound the smallest shared voltage offset in consecutive GITT readings."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SPARSE = HERE.with_name("yuan-gitt-sparse-reading-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/yuan-gitt-sparse-reading-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(SPARSE))
from run_sparse_reading import admitted_rests, bind as bind_sparse, claim, digest, encode, need, read
from geometry import forecast


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["sparse_reading_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned prior sparse-reading receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS" and receipt["byte_identical_replay"],
         "verified original sparse-reading comparison")
    for path, expected in receipt["files_sha256"].items():
        source = OWNER / path
        need(source.is_relative_to(OWNER) and source.resolve() == source and digest(source) == expected,
             "pinned source and prior evidence")
    _, parent, source, baseline, method = bind_sparse()
    need(read(SPARSE / "freeze.json") == method and digest(SPARSE / "freeze.json") == receipt["freeze_sha256"]
         and digest(SPARSE / "results/study.json") == receipt["study_sha256"], "pinned original study and capture")
    need(plan["forecast_s"] == parent["reference_s"] and plan["fit_prefix_end_s"] == max(parent["prefix_end_s"])
         and plan["exclude_at_s"] in parent["prefix_end_s"], "same full prefix and score roles")
    files = ("protocol.json", "README.md", "run_block_bias.py", "audit_block_bias.py", "verify_export.py")
    freeze = {"study": plan["study"], "sparse_reading_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, parent, source, baseline, freeze


def solve(readings, error, horizon, start, size, screen_end, final):
    block = range(start, start + size)
    left = right = None
    cuts = []
    while True:
        bias = Q(0)
        if left is not None:
            bias = max(bias, left)
        if right is not None:
            bias = min(bias, right)
        p, q = bias.numerator, bias.denominator
        scaled = [q * y - p * (t in block) for t, y in enumerate(readings)]
        for prefix in (scaled[:screen_end+1], scaled):
            card = forecast(prefix, q*error, horizon)
            if "prefix_obstruction" in card:
                break
        else:
            lo, hi = map(Q, card["oriented_endpoint_range_uV"])
            adjusted_final = final*q
            card["status"] = ("measured_below" if adjusted_final < lo-q*error
                              else "measured_above" if adjusted_final > hi+q*error else "covered")
            card["widened_halfwidth_uV"] = str((hi-lo)/2+q*error)
            return {"start_s": start, "bias_uV": str(bias), "cuts": cuts, "scaled_forecast": card}

        a, t, b = card["prefix_obstruction"]
        i = max(range(a+1), key=scaled.__getitem__)
        j = max(range(b+1), key=scaled.__getitem__)
        cuts.append([a, t, b, i, j])
        width = b-a
        base = (b-t)*readings[i] + (t-a)*readings[j] - width*(readings[t]+2*error)
        slope = width*(t in block) - (b-t)*(i in block) - (t-a)*(j in block)
        need(base + slope*bias > 0, "strictly separating chord")
        if not slope:
            break
        edge = Q(-base, slope)
        if slope > 0:
            right = edge if right is None else min(right, edge)
        else:
            left = edge if left is None else max(left, edge)
        if left is not None and right is not None and left > right:
            break
    return {"start_s": start, "bias_uV": None, "cuts": cuts}


def best_at_size(blocks):
    allowed = [block for block in blocks if block["bias_uV"] is not None]
    if not allowed:
        return []
    least = min(abs(Q(block["bias_uV"])) for block in allowed)
    return [b["start_s"] for b in allowed if abs(Q(b["bias_uV"])) == least]


def evaluate(plan, parent, source, baseline, marker):
    screen, stop, horizon = (plan[key] for key in ("exclude_at_s", "fit_prefix_end_s", "forecast_s"))
    error = plan["reading_halfwidth_uV"]
    rests = []
    for (address, voltage, final), old in zip(admitted_rests(parent, source), baseline["rests"], strict=True):
        need(all(old[k] == v for k, v in address.items()) and old["oriented_final_reading_uV"] == final,
             "same measured rest and held-out reading")
        early = forecast(voltage[:screen+1], error, horizon)
        role, = (r for r in old["forecasts"] if r["prefix_s"] == screen and r["reading_halfwidth_mV"]*1000 == error)
        need(("prefix_obstruction" in early) == (role["status"] == "prefix_excluded"), "same excluded cohort")
        if role["status"] != "prefix_excluded":
            continue
        by_size = {}
        for size in plan["block_sizes_samples"]:
            blocks = [solve(voltage[:stop+1], error, horizon, t, size, screen, final) for t in range(screen+1)]
            by_size[str(size)] = {"blocks": blocks, "best_starts_s": best_at_size(blocks)}
        rests.append(address | {"by_block_size": by_size})
    need(len(rests) == 6 and all(r["direction"] == "discharge" for r in rests), "all six prior discharge exclusions")
    return marker | {"rests": rests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, parent, source, baseline, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh shared-offset study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned shared-offset method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        need(read(first) == marker and digest(study) == args.study_sha256, "pinned shared-offset result")
    if args.action == "audit":
        from audit_block_bias import audit
        sys.stdout.buffer.write(encode(audit(plan, parent, source, baseline, read(study), marker)
                                       | {"study_sha256": args.study_sha256}))
        return
    outcome = evaluate(plan, parent, source, baseline, marker)
    if args.action == "capture":
        claim(study, outcome)
    else:
        need(study.read_bytes() == encode(outcome), "exact shared-offset replay")
    print(digest(study))


if __name__ == "__main__":
    main()
