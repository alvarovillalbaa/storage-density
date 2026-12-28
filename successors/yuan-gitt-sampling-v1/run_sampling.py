"""Certify GITT endpoint bounds on registered physical sample clocks."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from functools import cache
import gzip
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-sparse-reading-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/yuan-gitt-sparse-reading-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_sampling.py", "audit_sampling.py")

sys.path.insert(0, str(PARENT))
import run_sparse_reading as parent
from run_sparse_reading import admitted_rests, append_hull, claim, digest, encode, need, read, tangent, vertices


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned one-second forecast receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
         and receipt["byte_identical_replay"], "verified one-second forecast and independent proof")
    for path, expected in receipt["files_sha256"].items():
        source = OWNER / path
        need(source.resolve() == source and source.is_relative_to(OWNER) and digest(source) == expected,
             "pinned source and predecessor files")
    predecessor, prior, source, _, method = parent.bind()
    outcome = PARENT / "results/study.json"
    need(digest(parent.FREEZE) == receipt["freeze_sha256"] and read(parent.FREEZE) == method
         and digest(outcome) == receipt["study_sha256"]
         and read(PARENT / "results/first-attempt.json") == {"study": predecessor["study"], "freeze_sha256": receipt["freeze_sha256"]},
         "same first one-second capture")
    need(set(plan["prefix_end_s"]) <= set(prior["prefix_end_s"])
         and plan["reading_halfwidth_mV"] == predecessor["reading_halfwidth_mV"]
         and set(plan["discard_budgets"]) <= set(predecessor["maximum_discarded_samples"]), "same comparison roles")
    freeze = {"study": plan["study"], "parent_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, prior, source, read(outcome), freeze


def schedules(plan):
    for delay in plan["prefix_end_s"]:
        for stride in plan["strides_s"]:
            need(delay % stride == 0, "regular clock includes final prefix time")
            regular = set(range(0, delay+1, stride))
            for early in plan["early_window_s"]:
                yield (delay, stride, early), tuple(sorted(regular | set(range(early+1))))


def certificate(prefix, error, horizon, removed):
    retained = tuple(t for t in prefix if t not in removed)
    hull, support = [], {}
    level = anchor = None
    best_num, best_den, best_pair = 0, 1, None
    for t in retained:
        reading = prefix[t]
        cap = reading + error
        if hull:
            a, lower = tangent(hull, t, cap)
            num = cap*(t-a)+(horizon-t)*(cap-lower)
            if best_pair is None or num*best_den < best_num*(t-a):
                best_num, best_den, best_pair = num, t-a, [a, support[a], t]
        if level is None or reading-error > level:
            level, anchor = reading-error, t
        support[t] = anchor
        append_hull(hull, (t, level))

    for (a, left), (b, right) in zip(hull, hull[1:]):
        for t in retained[bisect_left(retained, a):bisect_right(retained, b)]:
            if left*(b-t)+right*(t-a) > (prefix[t]+error)*(b-a):
                return {"conflict": [a, t, b], "support_s": [support[a], support[b]]}
    hi = Q(best_num, best_den)
    need(best_pair is not None and hi >= level, "feasible prefix admits a flat continuation")
    upper = hull.copy()
    append_hull(upper, (horizon, hi))
    append_hull(hull, (horizon, level))
    return {"range_uV": [str(level), str(hi)], "lower_s": anchor, "upper_s": best_pair,
            "lower_curve": vertices(hull), "upper_curve": vertices(upper)}


def forecast(prefix, error, horizon, budgets, final):
    proofs = {}

    @cache
    def search(removed, budget, goal):
        if removed not in proofs:
            proofs[removed] = certificate(prefix, error, horizon, removed)
        saved = proofs[removed]
        winner = None
        if "conflict" in saved:
            supports = {*saved["support_s"], saved["conflict"][1]}
        else:
            lo, hi = map(Q, saved["range_uV"])
            if goal == "match":
                if lo <= final+error and hi >= final-error:
                    return Q(0), removed
                side = "upper" if hi < final-error else "lower"
            else:
                side = goal
                winner = (lo if side == "lower" else -hi, removed)
            supports = {saved["lower_s"]} if side == "lower" else set(saved["upper_s"][1:])
        if budget:
            for t in sorted(supports):
                child = search(tuple(sorted((*removed, t))), budget-1, goal)
                if child is not None and (winner is None or child < winner):
                    winner = child
                    if goal == "match":
                        break
        return winner

    endpoints = [(search((), k, "lower"), search((), k, "upper")) for k in budgets]
    arms = {}
    for k, (lower, upper) in zip(budgets, endpoints, strict=True):
        if lower is None:
            need(upper is None, "endpoints agree on infeasibility")
            arms[str(k)] = {"status": "prefix_excluded"}
            continue
        lo, low_mask = lower
        negative_hi, high_mask = upper
        hi = -negative_hi
        match = search((), k, "match")
        arms[str(k)] = {"status": "covered" if match else "heldout_incompatible",
                        "oriented_endpoint_range_uV": [str(lo), str(hi)],
                        "widened_halfwidth_uV": str((hi-lo)/2+error),
                        "lower_removed_s": low_mask, "upper_removed_s": high_mask,
                        "heldout_removed_s": match[1] if match else None}
    search.cache_clear()
    states = [{"removed_s": mask, **proof} for mask, proof in sorted(proofs.items())]
    return {"by_budget": arms, "states": states}


def tallies(now, dense, target):
    counts = Counter({"total": 1, now["status"]: 1})
    if dense["status"] == "prefix_excluded":
        counts["dense_prefix_excluded"] = 1
        counts["dense_exclusion_retained"] = int(now["status"] == "prefix_excluded")
    else:
        need(now["status"] != "prefix_excluded", "thinning cannot exclude a dense-compatible prefix")
        lo, hi = map(Q, now["oriented_endpoint_range_uV"])
        a, b = map(Q, dense["oriented_endpoint_range_uV"])
        need(lo <= a <= b <= hi and (dense["status"] != "covered" or now["status"] == "covered"),
             "sample removal expands the feasible endpoints")
    precise = now["status"] == "covered" and Q(now["widened_halfwidth_uV"]) <= target
    dense_precise = dense["status"] == "covered" and Q(dense["widened_halfwidth_uV"]) <= target
    counts.update({"covered_within_target": int(precise), "dense_covered_within_target": int(dense_precise),
                   "dense_target_retained": int(precise and dense_precise)})
    return counts


def evaluate(plan, prior, source, baseline, marker):
    designs = tuple(schedules(plan))
    budgets = plan["discard_budgets"]
    horizon, error, target = prior["reference_s"], plan["reading_halfwidth_mV"]*1000, prior["maximum_midpoint_error_mV"]*1000
    scores = {key: {str(k): Counter() for k in budgets} for key, _ in designs}
    rests = []
    for (address, readings, final), before in zip(admitted_rests(prior, source), baseline["rests"], strict=True):
        need(all(before[k] == v for k, v in address.items()) and before["oriented_final_reading_uV"] == final,
             "same complete archive and held-out value")
        dense = {row["prefix_s"]: row["by_budget"] for row in before["forecasts"]}
        cases = []
        for key, times in designs:
            row = forecast({t: readings[t] for t in times}, error, horizon, budgets, final)
            for k, forecast_arm in row["by_budget"].items():
                scores[key][k].update(tallies(forecast_arm, dense[key[0]][k], target))
            cases.append(row)
        rests.append(address | {"oriented_final_reading_uV": final, "cases": cases})
    need(len(rests) == 200, "all admitted rests and explicit failures")
    design_rows = [{"prefix_s": p, "stride_s": d, "early_window_s": w, "reads": len(times), "scores": scores[p, d, w]}
                   for (p, d, w), times in designs]
    return marker | {"designs": design_rows, "rests": rests}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh sampling experiment")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned sampling method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json.gz"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        with result.open("xb") as f:
            f.write(gzip.compress(encode(evaluate(*inputs, marker)), mtime=0))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned first sampling result")
    captured = gzip.decompress(result.read_bytes())
    if args.action == "replay":
        need(captured == encode(evaluate(*inputs, marker)), "byte-identical sampling replay after decompression")
        print(args.study_sha256)
    else:
        from audit_sampling import audit
        import json
        proof = audit(*inputs, json.loads(captured), marker)
        sys.stdout.buffer.write(encode(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
