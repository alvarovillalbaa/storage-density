"""Certify GITT forecast and shape sensitivity to every single known dropout."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import gzip
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-sampling-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/yuan-gitt-sampling-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_single_drop.py", "audit_single_drop.py")

sys.path.insert(0, str(PARENT))
import run_sampling as parent
from run_sampling import admitted_rests, claim, digest, encode, forecast, need, read


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    proof = read(RECEIPT)
    need(pin == digest(RECEIPT) and proof["status"] == proof["independent_audit"]["status"] == "PASS"
         and proof["byte_identical_canonical_replay"], "pinned sparse-clock comparison")
    for path, expected in proof["files_sha256"].items():
        source = OWNER / path
        need(source.resolve() == source and source.is_relative_to(OWNER) and digest(source) == expected,
             f"pinned original bytes: {path}")
    parent_plan, prior, source, dense, method = parent.bind()
    result = PARENT / "results/study.json.gz"
    need(digest(parent.FREEZE) == proof["freeze_sha256"] and read(parent.FREEZE) == method
         and digest(result) == proof["study_sha256"], "same parent freeze and result")
    archived = json.loads(gzip.decompress(result.read_bytes()))
    need(archived["freeze_sha256"] == proof["freeze_sha256"] and archived["study"] == parent_plan["study"], "same archived clocks")
    freeze = {"study": plan["study"], "parent_receipt_sha256": pin,
              "files_sha256": {path: digest(HERE / path) for path in FILES}}
    return (plan, prior, source, dense, archived), freeze


def clocks(plan):
    for early, backup in product(plan["early_windows_s"], plan["backups_s"]):
        late = set(range(0, plan["prefix_s"]+1, plan["stride_s"]))
        if backup is not None:
            need(early < backup < plan["prefix_s"] and backup not in late, "new backup time inside the prefix")
            late.add(backup)
        yield {"early_s": early, "backup_s": backup, "times_s": sorted(late | set(range(early+1)))}


def compact(proof, missing):
    zero, two = (proof["by_budget"][name] for name in ("0", "2"))
    need(two["status"] != "prefix_excluded", "two-discard baseline feasibility retained under known loss")
    return {"missing_s": missing, "zero_discard_status": zero["status"], "two_discard_status": two["status"],
            "range_uV": two["oriented_endpoint_range_uV"], "halfwidth_uV": two["widened_halfwidth_uV"]}


def summarize(designs, rests, target):
    out = []
    for index, design in enumerate(designs):
        counts = Counter()
        per_loss = {str(t): Counter() for t in design["times_s"]}
        greatest = Q(0)
        for rest in rests:
            no_loss, *drops = rest["clocks"][index]
            precise = [cell["two_discard_status"] == "covered" and Q(cell["halfwidth_uV"]) <= target
                       for cell in (no_loss, *drops)]
            excluded = [cell["zero_discard_status"] == "prefix_excluded" for cell in (no_loss, *drops)]
            counts["precise_no_loss"] += precise[0]
            counts["precise_every_loss"] += all(precise[1:])
            counts["dense_precise_retained_every_loss"] += rest["dense_precise"] and all(precise[1:])
            counts["dense_exclusions_no_loss"] += rest["dense_excluded"] and excluded[0]
            counts["dense_exclusions_every_loss"] += rest["dense_excluded"] and all(excluded[1:])
            counts["covered_every_loss"] += all(cell["two_discard_status"] == "covered" for cell in drops)
            for case, good, flag in zip(drops, precise[1:], excluded[1:], strict=True):
                stats = per_loss[str(case["missing_s"])]
                stats["precise"] += good
                stats["dense_exclusions"] += flag and rest["dense_excluded"]
                greatest = max(greatest, Q(case["halfwidth_uV"])-Q(no_loss["halfwidth_uV"]))
        out.append({"counts": counts, "per_loss_s": per_loss, "greatest_added_halfwidth_uV": str(greatest)})
    return out


def evaluate(plan, prior, source, dense, archived, marker):
    designs = list(clocks(plan))
    positions = {row["early_window_s"]: i for i, row in enumerate(archived["designs"])
                 if row["prefix_s"] == plan["prefix_s"] and row["stride_s"] == plan["stride_s"]}
    error, horizon = plan["reading_halfwidth_mV"]*1000, prior["reference_s"]
    target = prior["maximum_midpoint_error_mV"]*1000
    rows = []
    for (address, readings, final), before, initial in zip(admitted_rests(prior, source), archived["rests"], dense["rests"], strict=True):
        need(all(before[k] == initial[k] == v for k, v in address.items()) and
             final == before["oriented_final_reading_uV"] == initial["oriented_final_reading_uV"], "same source member and withheld observation")
        dense_arms, = [a["by_budget"] for a in initial["forecasts"] if a["prefix_s"] == plan["prefix_s"]]
        dense_precise = dense_arms["2"]["status"] == "covered" and Q(dense_arms["2"]["widened_halfwidth_uV"]) <= target
        dense_excluded = dense_arms["0"]["status"] == "prefix_excluded"
        cases = []
        for design in designs:
            times = design["times_s"]
            samples = {t: readings[t] for t in times}
            full = forecast(samples, error, horizon, plan["discard_budgets"], final)
            early = design["early_s"]
            if design["backup_s"] is None:
                expected = before["cases"][positions[early]]["by_budget"]
                need(encode(full["by_budget"]) == encode(expected), "repeat inherited no-loss clock")
            outcomes = [compact(full, None)]
            a, b = map(Q, outcomes[0]["range_uV"])
            for missing in times:
                active = samples.copy()
                del active[missing]
                result = compact(forecast(active, error, horizon, plan["discard_budgets"], final), missing)
                lo, hi = map(Q, result["range_uV"])
                need(lo <= a <= b <= hi and (result["two_discard_status"] == "covered" or
                     outcomes[0]["two_discard_status"] != "covered"), "dropping a known observation relaxes the model")
                outcomes.append(result)
            cases.append(outcomes)
        rows.append(address | {"dense_precise": dense_precise, "dense_excluded": dense_excluded, "clocks": cases})
    need(len(rows) == 200 and sum(r["dense_precise"] for r in rows) == 193
         and sum(r["dense_excluded"] for r in rows) == 6, "complete frozen study roster")
    return marker | {"designs": designs, "rests": rows, "summary": summarize(designs, rows, target)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh GITT dropout study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned GITT dropout method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json.gz"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        with result.open("xb") as stream:
            stream.write(gzip.compress(encode(evaluate(*inputs, marker)), mtime=0))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned first GITT dropout outcome")
    captured = gzip.decompress(result.read_bytes())
    if args.action == "replay":
        need(captured == encode(evaluate(*inputs, marker)), "byte-identical canonical dropout replay")
        print(args.study_sha256)
    else:
        from audit_single_drop import audit
        proof = audit(*inputs, json.loads(captured), marker)
        sys.stdout.buffer.write(encode(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
