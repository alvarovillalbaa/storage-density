"""Replay held-out end-of-rest predictions from measured voltage prefixes."""

import argparse
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
from io import TextIOWrapper
from itertools import islice
from pathlib import Path
import sys
from zipfile import ZipFile

from geometry import forecast

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-rest-delay-v1")
RECEIPT = OWNER / "docs/results/2026/11-27/yuan-gitt-rest-delay-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
sys.path.insert(0, str(PARENT))
from rest import HEADER, milliseconds, need
from run_rest import ARCHIVE, claim, digest, encode, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    need(digest(RECEIPT) == plan["parent_receipt_sha256"] and receipt["status"] == "PASS",
         "pinned source verification")
    manifest = PARENT / "results/export-manifest.json"
    need(digest(manifest) == receipt["files_sha256"][str(manifest.relative_to(OWNER))], "pinned source manifest")
    inputs = receipt["files_sha256"] | read(manifest)["files_sha256"]
    need(all(digest(OWNER / p) == h for p, h in inputs.items()), "verified rest input payload")
    source = read(PARENT / "results/study.json")
    need(digest(ARCHIVE) == source["source_sha256"]
         and digest(PARENT / "results/study.json") == receipt["checks"]["literal_audit"]["study_sha256"],
         "same measured rows and audited addresses")
    method = {
        "study": plan["study"],
        "files_sha256": {
            n: digest(HERE / n) for n in ("protocol.json", "README.md", "geometry.py", "run_prefix.py", "audit_prefix.py")
        },
        "bound_owner_files_sha256": inputs | {str(RECEIPT.relative_to(OWNER)): digest(RECEIPT)},
    }
    return plan, source, method


def sample_uV(row, number, t):
    need(int(row[0]) == number and row[1] == "Rest" and milliseconds(row[9]) == 1000 * t
         and Decimal(row[5]) == 0, "source address, rest clock and current")
    volts = Decimal(row[6])
    uv = volts * 1_000_000
    need(volts.is_finite() and len(volts.as_tuple().digits) <= 24
         and uv == uv.to_integral_value(), "exact integral microvolts")
    return int(uv)


def admitted_rests(plan, source):
    horizon = plan["reference_s"]
    end = max(plan["prefix_end_s"])
    need(0 < end < horizon, "separated prefix and final samples")
    with ZipFile(ARCHIVE) as archive:
        for label, cell in sorted(source["cells"].items()):
            with archive.open(cell["member"]) as f, TextIOWrapper(f, encoding="utf-8-sig", newline="") as stream:
                reader = csv.reader(stream, strict=True)
                need(tuple(next(reader)) == HEADER, "original voltage fields")
                consumed = 0
                for rest in cell["rests"]:
                    last = rest["reference_source_row"]
                    start = last - horizon
                    need(start > consumed, "ordered rest addresses")
                    window = islice(reader, start - consumed - 1, start - consumed + end)
                    sign = {"charge": -1, "discharge": 1}[rest["direction"]]
                    readings = [
                        sign * sample_uV(row, start + t, t) for t, row in enumerate(window)
                    ]
                    need(len(readings) == end + 1, "complete one-second prefix")
                    final_row = next(islice(reader, horizon - end - 1, None))
                    final = sample_uV(final_row, last, horizon)
                    need(Decimal(final) == Decimal(rest["reference_V"]) * 1_000_000,
                         "held-out voltage agrees with its source receipt")
                    consumed = last
                    yield {
                        "cell": label, "rest_step": rest["rest_step"], "direction": rest["direction"],
                        "pulse_duration_ms": rest["pulse_duration_ms"], "first_source_row": start,
                        "final_source_row": last,
                    }, readings, sign * final


def summary_for(groups, plan):
    counts = {}
    for group in groups:
        for bound in group["forecasts"]:
            key = f'{bound["prefix_s"]}:{bound["reading_halfwidth_mV"]}'
            for scope in (group["direction"], "all"):
                c = counts.setdefault(key, {}).setdefault(scope, Counter())
                c["total"] += 1
                c[bound["status"]] += 1
                if "widened_halfwidth_uV" in bound:
                    c["within_midpoint_budget"] += (
                        Fraction(bound["widened_halfwidth_uV"]) <= plan["maximum_midpoint_error_mV"] * 1000
                    )
                    c["covered_within_midpoint_budget"] += (
                        bound["status"] == "covered"
                        and Fraction(bound["widened_halfwidth_uV"]) <= plan["maximum_midpoint_error_mV"] * 1000
                    )
    return {key: {scope: dict(c) for scope, c in scopes.items()} for key, scopes in counts.items()}


def evaluate(plan, source, marker):
    groups = []
    for address, readings, measured in admitted_rests(plan, source):
        forecasts = []
        for t in plan["prefix_end_s"]:
            for budget in plan["reading_halfwidth_mV"]:
                eb = 1000 * budget
                row = forecast(readings[:t + 1], eb, plan["reference_s"])
                if "prefix_obstruction" in row:
                    row["status"] = "prefix_excluded"
                else:
                    lo, hi = map(Fraction, row["oriented_endpoint_range_uV"])
                    row["widened_halfwidth_uV"] = str((hi - lo) / 2 + eb)
                    row["status"] = (
                        "covered" if lo - eb <= measured <= hi + eb
                        else "measured_below" if measured < lo - eb else "measured_above"
                    )
                forecasts.append({"prefix_s": t, "reading_halfwidth_mV": budget, **row})
        groups.append(address | {"oriented_final_reading_uV": measured, "forecasts": forecasts})
    need(len(groups) == 200, "complete archive cohort")
    return marker | {"rests": groups, "summary": summary_for(groups, plan)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, source, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh prefix study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned prefix method")
    marker = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        need(digest(result) == args.study_sha256 and read(first) == marker, "pinned prefix outcome")
    if args.action == "audit":
        from audit_prefix import audit
        out = audit(plan, admitted_rests(plan, source), marker, read(result))
        sys.stdout.buffer.write(encode(out | {"study_sha256": args.study_sha256}))
        return
    value = evaluate(plan, source, marker)
    if args.action == "capture":
        claim(result, value)
    else:
        need(result.read_bytes() == encode(value), "byte-identical prefix replay")
    print(digest(result))


if __name__ == "__main__":
    main()
