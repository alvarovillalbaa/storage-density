"""Certify finite-rest endpoints under sparse unknown prefix readings."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-prefix-bounds-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/yuan-gitt-prefix-bounds-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_sparse_reading.py", "audit_sparse_reading.py")

sys.path.insert(0, str(PARENT))
import run_prefix as parent
from geometry import append_hull, tangent, vertices
from run_prefix import admitted_rests, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt_pin = plan["parent_receipt_sha256"]
    need(digest(RECEIPT) == receipt_pin, "pinned original forecast receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS" and receipt["exact_replay"],
         "verified original forecast and independent proof")
    for path, pin in receipt["files_sha256"].items():
        file = (OWNER / path).resolve()
        need(file.is_relative_to(OWNER) and digest(file) == pin, "verified original source")
    prior, source, method = parent.bind()
    outcome = PARENT / "results/study.json"
    need(digest(parent.FREEZE) == receipt["freeze_sha256"] and read(parent.FREEZE) == method
         and digest(outcome) == receipt["study_sha256"]
         and read(PARENT / "results/first-attempt.json") == {"study": prior["study"], "freeze_sha256": receipt["freeze_sha256"]},
         "same first forecast capture")
    need(plan["reading_halfwidth_mV"] in prior["reading_halfwidth_mV"]
         and plan["maximum_discarded_samples"] == [0, 1, 2], "same one-millivolt reading allowance")
    freeze = {"study": plan["study"], "parent_receipt_sha256": receipt_pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, prior, source, read(outcome), freeze


def geometry(prefix, error, horizon, removed):
    """Derive a certificate from the retained shape constraints."""
    excluded = set(removed)
    hull = []
    lower_from = {}
    largest = anchor = None
    max_num, max_den, limiting = 0, 1, None
    for t, y in enumerate(prefix):
        if t in excluded:
            continue
        upper = y+error
        if hull:
            a, ya = tangent(hull, t, upper)
            num = upper*(t-a)+(horizon-t)*(upper-ya)
            den = t-a
            if limiting is None or num*max_den < max_num*den:
                max_num, max_den, limiting = num, den, [a, lower_from[a], t]
        if largest is None or y-error > largest:
            largest, anchor = y-error, t
        lower_from[t] = anchor
        append_hull(hull, (t, largest))

    for (a, ya), (b, yb) in zip(hull, hull[1:]):
        for t in range(a, b+1):
            if t not in excluded and ya*(b-t)+yb*(t-a) > (b-a)*(prefix[t]+error):
                return {"conflict": [a, t, b], "lower_readings": [lower_from[a], lower_from[b]]}
    largest_final = Q(max_num, max_den)
    need(limiting is not None and largest_final >= largest, "retained prefix admits a flat continuation")
    maximum = hull.copy()
    append_hull(maximum, (horizon, largest_final))
    append_hull(hull, (horizon, largest))
    return {
        "endpoint_uV": [str(largest), str(largest_final)], "lower_reading": anchor, "upper_pair": limiting,
        "min_witness": vertices(hull), "max_witness": vertices(maximum),
    }


def scenario(prefix, err, horizon, budgets, reference):
    candidates = {}

    def certificate(erased):
        if erased not in candidates:
            candidates[erased] = geometry(prefix, err, horizon, erased)
        return candidates[erased]

    @cache
    def search(erased, remaining, task):
        card = certificate(erased)
        candidate = None
        if "conflict" in card:
            supports = {*card["lower_readings"], card["conflict"][1]}
        else:
            low, high = map(Q, card["endpoint_uV"])
            if task == "coverage":
                if low <= reference+err and high >= reference-err:
                    return erased
                task_side = "upper" if high < reference-err else "lower"
            else:
                candidate = (low if task == "lower" else high, erased)
                task_side = task
            supports = {card["lower_reading"]} if task_side == "lower" else set(card["upper_pair"][1:])
        if remaining:
            for sample in sorted(supports):
                need(sample not in erased, "a supporting reading is still present")
                new = search(tuple(sorted((*erased, sample))), remaining-1, task)
                if new is not None and (candidate is None
                                        or task == "lower" and new[0] < candidate[0]
                                        or task == "upper" and new[0] > candidate[0]):
                    candidate = new
                    if task == "coverage":
                        break
        return candidate

    # Complete the forecasts before using the held-out reading to check coverage.
    extremes = [(search((), k, "lower"), search((), k, "upper")) for k in budgets]
    arms = {}
    for k, (lower, upper) in zip(budgets, extremes, strict=True):
        if lower is None:
            need(upper is None, "both endpoint searches agree on feasibility")
            arms[str(k)] = {"status": "prefix_excluded"}
            continue
        value_lo, mask_lo = lower
        value_hi, mask_hi = upper
        cover = search((), k, "coverage")
        status = "covered" if cover is not None else "heldout_incompatible"
        arms[str(k)] = {
            "status": status, "oriented_endpoint_range_uV": [str(value_lo), str(value_hi)],
            "widened_halfwidth_uV": str((value_hi-value_lo)/2+err),
            "lower_removed_s": mask_lo, "upper_removed_s": mask_hi, "heldout_removed_s": cover,
        }
    search.cache_clear()
    states = [{"removed_s": k, **v} for k, v in sorted(candidates.items(), key=lambda item: (len(item[0]), item[0]))]
    return {"by_budget": arms, "states": states}


def check_parent(row, old):
    if old["status"] == "prefix_excluded":
        need(row["status"] == "prefix_excluded", "exact zero-discard exclusion parity")
    else:
        need(row["oriented_endpoint_range_uV"] == old["oriented_endpoint_range_uV"]
             and row["widened_halfwidth_uV"] == old["widened_halfwidth_uV"]
             and (row["status"] == "covered") == (old["status"] == "covered"),
             "exact zero-discard endpoint and coverage parity")


def summarize(rows, target):
    groups = {}
    for rest in rows:
        for arm in rest["forecasts"]:
            for budget, row in arm["by_budget"].items():
                cohorts = groups.setdefault(f'{arm["prefix_s"]}:{budget}', {})
                for name in ("all", rest["direction"]):
                    count = cohorts.setdefault(name, Counter())
                    count["total"] += 1
                    count[row["status"]] += 1
                    if row["status"] == "covered" and Q(row["widened_halfwidth_uV"]) <= target:
                        count["covered_within_midpoint_budget"] += 1
    return groups


def evaluate(plan, prior, source, baseline, marker):
    results = []
    horizon = prior["reference_s"]
    err = plan["reading_halfwidth_mV"]*1000
    for (address, readings, final), old in zip(admitted_rests(prior, source), baseline["rests"], strict=True):
        need(all(old[k] == v for k, v in address.items()) and old["oriented_final_reading_uV"] == final, "same observed archive")
        original = {x["prefix_s"]: x for x in old["forecasts"] if x["reading_halfwidth_mV"] == plan["reading_halfwidth_mV"]}
        forecasts = []
        for delay in prior["prefix_end_s"]:
            row = scenario(readings[:delay+1], err, horizon, plan["maximum_discarded_samples"], final)
            check_parent(row["by_budget"]["0"], original[delay])
            forecasts.append({"prefix_s": delay, **row})
        results.append(address | {"oriented_final_reading_uV": final, "forecasts": forecasts})
    need(len(results) == 200, "complete 200-rest cohort")
    target = prior["maximum_midpoint_error_mV"]*1000
    return marker | {"rests": results, "summary": summarize(results, target)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh sparse reading experiment")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned sparse reading method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(*inputs, marker))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned first sparse reading result")
    if args.action == "replay":
        need(result.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical sparse reading replay")
        print(args.study_sha256)
    else:
        from audit_sparse_reading import audit
        proof = audit(*inputs, read(result), marker)
        sys.stdout.buffer.write(encode(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
