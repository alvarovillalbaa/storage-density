"""Freeze and compare same-cell GITT slope projections across rest labels."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

from intervals import compare

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
METHOD = ("README.md", "protocol.json", "intervals.py", "run_pool.py", "audit_pool.py", "tests/test_pool.py")
MARKER = HERE / "results/first-attempt.json"
STUDY = HERE / "results/study.json"
TAPE = "successors/gitt-recovery-v1/results/source-rows.csv.gz"
SOURCES = {
    "slope": ("11-25", "gitt-slope-range", "results/study.json"),
    "transfer": ("11-25", "gitt-rate-transfer", "results/study.json"),
    "pulse": ("11-24", "gitt-pulse", "results/study.json"),
    "recovery": ("11-21", "gitt-recovery", "results/source-rows.csv.gz"),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()


def claim(path, record):
    with path.open("xb") as f:
        f.write(encode(record))


def source(plan):
    input_pins, data = {}, {}
    for tag, (date, slug, role) in SOURCES.items():
        receipt = f"docs/results/2026/{date}/{slug}-verification.json"
        pin = plan["source_receipt_sha256"][tag]
        need(digest(OWNER / receipt) == pin, f"{tag} receipt digest")
        saved = read(OWNER / receipt)
        need(saved["status"] == "PASS", f"{tag} verified upstream")
        stage = Path("successors") / f"{slug}-v1"
        input_pins[receipt] = pin
        for local in ("freeze.json", role):
            name = str(stage / local)
            files = saved["files_sha256"]
            key = name if name in files else f"storage-density/{name}"
            h = files[key]
            need(digest(OWNER / name) == h, f"{tag} {local} pin")
            input_pins[name] = h
        if tag != "recovery":
            table = read(OWNER / stage / role)
            need(table["version"] == f"en02/{slug}/1.0.0" and table["status"] == "PASS" and
                 table["freeze_sha256"] == input_pins[str(stage/"freeze.json")], "same upstream version")
            data[tag] = table
    return data, input_pins


def frozen(plan, pins):
    return {"study": plan["study"], "before_first_pooled_slope": True, "input_files_sha256": pins,
            "files_sha256": {p: digest(HERE / p) for p in METHOD}}


def verify_freeze(plan, pin, pins):
    f = HERE / "freeze.json"
    need(digest(f) == pin and read(f) == frozen(plan, pins), "frozen pooling method and source")


def marker(pin):
    return {"exclusive_first_capture": True, "freeze_sha256": pin}


def charge(pulses):
    starts = {(r["rest_label_min"], r["source_first"]): r["pulse"] for r in pulses}
    counts, out = Counter(), {}
    previous_label = None
    with gzip.open(OWNER / TAPE, "rt", encoding="ascii", newline="") as f:
        reader = csv.DictReader(f)
        need(reader.fieldnames == ["rest_label_minutes", "source_row", "time_s_hex", "current_A_hex",
                                   "voltage_V_hex"], "exact electrical tape fields")
        for row in reader:
            label, index = int(row["rest_label_minutes"]), int(row["source_row"])
            t, current = Q(float.fromhex(row["time_s_hex"])), -Q(float.fromhex(row["current_A_hex"]))
            if label != previous_label:
                need(t == 0 and index == 0 and label not in counts, "unique contiguous electrical records")
                lo = hi = Q(0)
            else:
                dt = t - time_before
                need(dt > 0, "strict electrical clock")
                lo += dt * min(last, current)
                hi += dt * max(last, current)
            need(index == counts[label], "literal sample rows")
            active = current >= Q(1, 2)
            if (label, index) in starts:
                need(active and (label != previous_label or last < Q(1,2)), "same active start")
                out.setdefault(starts[label, index], {})[label] = [lo/3600, hi/3600]
            counts[label] += 1
            previous_label, time_before, last = label, t, current
    need(sum(counts.values()) == 176320 and sum(len(v) for v in out.values()) == len(starts) == 190,
         "complete electrical and pulse denominators")
    return out, dict(counts)


def charge_spread(boxes):
    low = max(Q(0), max(lo for lo, _ in boxes) - min(hi for _, hi in boxes))
    high = max((a[1] - b[0] for a, b in permutations(boxes, 2)), default=Q(0))
    return [low, high]


def slope_box(projection):
    lo, hi = projection["endpoints"]
    inner = [Q(lo["point_V_per_sqrt_s"][0]), Q(hi["point_V_per_sqrt_s"][0])]
    outer = [Q(lo["outer_slope_V_per_sqrt_s"]), Q(hi["outer_slope_V_per_sqrt_s"])]
    need(0 <= outer[0] <= inner[0] <= inner[1] <= outer[1], "directed slope interval")
    return inner, outer


def group_source(data):
    raw = defaultdict(list)
    partner = {(r["budget_V"], r["pulse"], r["rest_label_minutes"]): r for r in data["transfer"]["rows"]}
    need(len(partner) == len(data["slope"]["rows"]) == 73, "shape source denominator")
    for row in data["slope"]["rows"]:
        key = row["budget_V"], row["pulse"]
        label = row["rest_label_minutes"]
        raw[key].append((label, row, partner.pop((*key, label))))
    need(not partner, "paired slope rows")
    return {key: sorted(rows, key=lambda x: x[0]) for key, rows in raw.items()}


def pooled_inputs(rows, family, policy):
    projections, declined = [], []
    for label, slope, transfer in rows:
        s = next(r for r in slope["families"] if r["family"] == family)
        if policy == "held_out_rate_cap":
            t = next(r for r in transfer["families"] if r["family"] == family)
            if t["status"] != "COMPATIBLE":
                declined.append([label, t["status"]])
                continue
            projections.append(slope_box(t["projection"]))
        else:
            projections.append(slope_box(s["projections"][int(policy == "without_rate_cap")]))
    return projections, declined


def summarize(groups, plan):
    counts = {policy: Counter() for policy in plan["policies"]}
    primary = {policy: Counter() for policy in plan["policies"]}
    for row in groups:
        for family in row["families"].values():
            for policy, card in family.items():
                status = card["constant_status"]
                counts[policy][status] += 1
                if row["budget_V"] == plan["primary_budget_V"]:
                    primary[policy][status] += 1
    return {"all_pooled_constant": counts, "primary_pooled_constant": primary,
            "multi_record_groups": sum(len(row["rest_labels_minutes"]) > 1 for row in groups),
            "singleton_groups": sum(len(row["rest_labels_minutes"]) == 1 for row in groups)}


def solve(plan, pin, data, pins):
    charge_by_pulse, samples = charge(data["pulse"]["pulses"])
    response = []
    for (budget, pulse), rows in sorted(group_source(data).items(), key=lambda r: (Q(r[0][0]), r[0][1])):
        times = [point[0] for point in rows]
        card = {"budget_V": budget, "pulse": pulse, "rest_labels_minutes": times, "families": {}}
        if len(times) > 1:
            card["charge_spread_Ah"] = charge_spread([charge_by_pulse[pulse][t] for t in times])
            for family in plan["families"]:
                bank = card["families"].setdefault(family, {})
                for policy in plan["policies"]:
                    limits, refused = pooled_inputs(rows, family, policy)
                    if refused:
                        status = "individual_exclusion" if any(x[1] == "EXCLUDED" for x in refused) else "individual_unresolved"
                        bank[policy] = {"constant_status": status, "nonadmitted_labels": refused}
                    else:
                        inner, outer = zip(*limits, strict=True)
                        bank[policy] = compare(inner, outer, times)
        response.append(card)
    overall_charge = []
    threshold = Q(plan["charge_spread_threshold_Ah"])
    for ordinal, values in sorted(charge_by_pulse.items()):
        need(list(sorted(values)) == plan["labels_minutes"], "all five electrically recorded start labels")
        spread = charge_spread(list(values.values()))
        status = "within_half_step" if spread[1] <= threshold else (
            "exceeds_half_step" if spread[0] > threshold else "bracket_crosses_half_step")
        overall_charge.append({"pulse": ordinal, "by_label_Ah": values, "spread_Ah": spread, "half_step_status": status})
    return {"study": plan["study"], "freeze_sha256": pin, "input_files_sha256": pins, "samples_by_record": samples,
            "charge_at_pulse_start": overall_charge, "pooled": response, "counts": summarize(response, plan)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    data, pins = source(plan)
    if args.action == "freeze":
        need(not MARKER.exists() and not STUDY.exists(), "study attempt already exists")
        claim(HERE/"freeze.json", frozen(plan, pins))
        print(digest(HERE/"freeze.json"))
        return
    pin = args.freeze_sha256
    verify_freeze(plan, pin, pins)
    if args.action == "capture":
        MARKER.parent.mkdir(exist_ok=True)
        claim(MARKER, marker(pin))
        claim(STUDY, solve(plan, pin, data, pins))
    else:
        need(MARKER.read_bytes() == encode(marker(pin)), "exclusive first pooling attempt")
        need(STUDY.read_bytes() == encode(solve(plan, pin, data, pins)), "byte-exact pooled study")
    print(digest(STUDY))


if __name__ == "__main__":
    main()
