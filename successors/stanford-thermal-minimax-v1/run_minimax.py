"""Fit the closed passive thermal family with exact uniform error bounds."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import combinations, pairwise, product
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
RECEIPT = OWNER / "docs/results/2026/11-27/stanford-intermediate-rate-verification.json"
EXPORT = OWNER / "successors/stanford-intermediate-rate-v1/results/export-manifest.json"
SOURCE = ("successors/stanford-discharge-energy-v1/step5.csv.gz",
          "successors/stanford-intermediate-rate-v1/step5-2c.csv.gz")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def claim(path, value):
    with path.open("xb") as file:
        file.write(encode(value))


def bind():
    plan = read(HERE / "protocol.json")
    receipt_pin = plan["producer_receipt_sha256"]
    source_pin = plan["producer_manifest_sha256"]
    need(digest(RECEIPT) == receipt_pin and digest(EXPORT) == source_pin, "pinned Stanford intake")
    receipt = read(RECEIPT)
    manifest = read(EXPORT)
    need(receipt["status"] == "PASS" and receipt["source"]["dataset_doi"] == plan["dataset_doi"]
         and receipt["checks"]["independent_cutoff_work_checks_all_rates"] == 108, "verified 108-trace archive")
    source_files = {}
    for relative in SOURCE:
        path = OWNER / relative
        h = manifest[relative]
        need(path.resolve() == path and path.is_relative_to(OWNER) and digest(path) == h, "sealed source extract")
        source_files[relative] = h
    files = ("protocol.json", "README.md", "run_minimax.py", "audit_minimax.py")
    freeze = {"study": plan["study"], "producer_receipt_sha256": receipt_pin, "producer_manifest_sha256": source_pin,
              "files_sha256": {p: digest(HERE / p) for p in files}, "source_sha256": source_files}
    return plan, freeze


def identities(plan):
    return {f"{m}_k{k}_{r}C_{t:02d}degC.xlsx": (m, k, t, r)
            for m, k, t, r in product(plan["models"], range(1, plan["cells_per_model"]+1),
                                      plan["temperatures_C"], plan["rate_labels_C"])}


def observations(names):
    rows = defaultdict(list)
    for source, rates in zip(SOURCE, ((1, 3), (2,)), strict=True):
        with gzip.open(OWNER / source, "rt", encoding="ascii", newline="") as stream:
            tape = csv.reader(stream)
            need(next(tape) == ["workbook", "step_s", "voltage_v", "current_a", "surface_c"], "temperature source schema")
            for name, time, _, _, temperature in tape:
                need(name in names and names[name][-1] in rates, "same workbook identity and extract")
                rows[name].append((Q(time), Q(temperature)))
    need(rows.keys() == names.keys(), "complete registered temperature roster")
    for name, trace in rows.items():
        need(len(trace) > 1 and all(a[0] < b[0] for a, b in pairwise(trace)), f"strict source clock {name}")
    return rows


def sample(trace, times):
    clock, values = zip(*trace, strict=True)
    if clock[-1]-clock[0] < times[-1]:
        return None
    result = []
    for query in times:
        t = clock[0]+query
        j = bisect_left(clock, t)
        if t == clock[j]:
            result.append(values[j])
        else:
            result.append(values[j-1]+(values[j]-values[j-1])*(t-clock[j-1])/(clock[j]-clock[j-1]))
    return result


def abscissae(x, count):
    sums = [Q(0)]
    for _ in range(count-1):
        sums.append(1+x*sums[-1])
    return sums


def residuals(values, x):
    steps = abscissae(x, len(values))
    for i, j, k in combinations(range(len(values)), 3):
        change = values[k]-values[i]
        w = steps[j-i]/steps[k-i]
        residual = values[j]-values[i]-w*change
        yield residual if change >= 0 else -residual


def directed(values, x):
    errors = list(residuals(values, x))
    return max(errors)/2, -min(errors)/2


def witness(values, x, bound):
    steps = abscissae(x, len(values))
    lower, upper = [], []
    for i, j in combinations(range(len(steps)), 2):
        width = steps[j]-steps[i]
        diff = values[j]-values[i]
        if width:
            lower.append((diff-2*bound)/width)
            upper.append((diff+2*bound)/width)
        else:
            need(abs(diff) <= 2*bound, "same plateau ordinate is allowed")
    b = max(lower)
    need(b <= min(upper), "nonempty increment range")
    a = max(y-bound-b*s for s, y in zip(steps, values, strict=True))
    need(all(abs(a+b*s-y) <= bound for s, y in zip(steps, values, strict=True)), "attaining trajectory")
    return [a, b]


def minimax(values, trials):
    a, b = Q(0), Q(1)
    at_a, at_b = directed(values, a), directed(values, b)
    linear = max(at_b)
    if at_a[0] >= at_a[1]:
        point, lower, upper, bracket = a, at_a[0], at_a[0], [a, a]
    elif at_b[1] >= at_b[0]:
        point, lower, upper, bracket = b, at_b[1], at_b[1], [b, b]
    else:
        for _ in range(trials):
            mid = (a+b)/2
            test = directed(values, mid)
            if test[0] < test[1]:
                a, at_a = mid, test
            else:
                b, at_b = mid, test
        bracket = [a, b]
        lower = max(at_a[0], at_b[1])
        upper, point = min((max(at_a), a), (max(at_b), b))
    return {"minimum_error_K": [lower, upper], "retention_bracket": bracket, "witness_retention": point,
            "witness_coefficients": witness(values, point, upper), "linear_error_K": linear,
            "constant_error_K": (max(values)-min(values))/2}


def summarize(plan, results):
    grouped = defaultdict(list)
    for row in results.values():
        model, _, temp, rate = row["identity"]
        grouped[model, temp, rate].append(row)
    summary = {}
    for (m, t, r), rows in sorted(grouped.items()):
        bounds = [list(map(Q, row["minimum_error_K"])) for row in rows if row["status"] == "bounded"]
        budget_counts = {}
        for key in plan["sample_error_budgets_K"]:
            q = Q(key)
            counts = dict(compatible=0, excluded=0, open=0, unavailable=len(rows)-len(bounds))
            for lo, hi in bounds:
                counts["compatible" if hi <= q else "excluded" if lo > q else "open"] += 1
            budget_counts[key] = counts
        summary.setdefault(m, {}).setdefault(str(t), {})[str(r)] = {
            "classification": budget_counts,
            "median_required_error_K": [median(col) for col in zip(*bounds, strict=True)] if bounds else None,
        }
    return summary


def evaluate(plan, marker):
    names = identities(plan)
    raw = observations(names)
    rows = {}
    counts = Counter()
    for name, identity in sorted(names.items()):
        readings = sample(raw[name], plan["times_s"])
        counts["archive_rows"] += len(raw[name])
        row = rows[name] = {"identity": list(identity), "grid_surface_C": readings}
        if readings is None:
            row["status"] = "support_short"
            counts["support_short"] += 1
            continue
        row.update(minimax(readings, plan["retention_bisection_steps"]), status="bounded")
        lo, hi = row["minimum_error_K"]
        need(0 <= lo <= hi and hi-lo <= Q(plan["error_enclosure_width_K"]), "registered minimum-error enclosure")
        counts["bounded"] += 1
    return marker | {"times_s": plan["times_s"], "counts": dict(counts), "rows": rows, "summary": summarize(plan, rows)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh thermal minimax study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == freeze and digest(FREEZE) == args.freeze_sha256, "pinned thermal minimax freeze")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(plan, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned thermal minimax outcome")
    if args.action == "replay":
        need(study.read_bytes() == encode(evaluate(plan, marker)), "byte-identical thermal minimax replay")
        print(args.study_sha256)
    else:
        from audit_minimax import audit
        sys.stdout.buffer.write(encode(audit(plan, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
