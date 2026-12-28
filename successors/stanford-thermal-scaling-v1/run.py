"""Freeze and replay matched 1C-to-3C surface-temperature forecasts."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import re

from thermal import Trace, estimate, fit


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-discharge-energy-v1")
SOURCE = PARENT / "step5.csv.gz"
RECEIPT = OWNER / "docs/results/2026/11-25/stanford-discharge-energy-verification.json"
FROZEN = ("README.md", "protocol.json", "thermal.py", "run.py", "audit.py", "tests/test_thermal.py")
NANO = 10 ** 9


def need(test, label):
    if not test:
        raise ValueError(label)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def serialized(body):
    return (json.dumps(body, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()


def bind(plan):
    need(sha(RECEIPT) == plan["source_receipt_sha256"], "pinned Stanford source receipt")
    r = load(RECEIPT)
    need(r["source_doi"] == plan["dataset_doi"]
         and r["step5_extract"]["sha256"] == plan["projection_sha256"] == sha(SOURCE),
         "accepted projection and source")
    need(r["frozen_protocol"]["sha256"] == sha(PARENT / "freeze.json"), "unchanged source freeze")
    for name, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        need(sha(PARENT / name) == pin, f"unchanged source file {name}")
    return r["step5_extract"]


def traces(source):
    result = {}
    points = 0
    with gzip.open(SOURCE, "rt", encoding="ascii", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        need(next(reader) == ["workbook", "step_s", "voltage_v", "current_a", "surface_c"], "source field names")
        for workbook, rows in groupby(reader, key=lambda r: r[0]):
            model, cell, rate, amb = re.fullmatch(r"(LFP|NCA|NMC)_k([1-6])_(1|3)C_(05|25)degC\.xlsx", workbook).groups()
            key = model, int(cell), int(amb), int(rate)
            need(key not in result, "distinct workbook roles")
            data = [(D(t), D(temperature), -D(i)) for _, t, _, i, temperature in rows]
            times, temperatures, currents = zip(*data, strict=True)
            need(all(v.is_finite() for r in data for v in r) and min(currents) > 0
                 and all(a < b for a, b in zip(times, times[1:])), "finite observations, increasing time and positive load")
            result[key] = Trace(tuple(t - times[0] for t in times), temperatures, currents[0])
            points += len(data)
    need(len(result) == source["workbooks"] and points == source["samples"], "complete source projection")
    return result


def quantized(value):
    return int((value * NANO).to_integral_value(rounding=ROUND_HALF_EVEN))


def score(rows):
    table = defaultdict(list)
    for r in rows:
        errors = {name: value - r["observed_nK"] for name, value in r["forecasts_nK"].items()}
        for group in ("pooled", f'{r["model"]}/{r["ambient_C"]}'):
            table[group, r["elapsed_s"]].append(errors)
    statistics = {}
    for (group, seconds), items in table.items():
        count = len(items)
        summary = {"cells": count, "arms": {}}
        for name in items[0]:
            signed = [item[name] for item in items]
            summary["arms"][name] = {"MAE_K": Q(sum(map(abs, signed)), count * NANO),
                                     "bias_K": Q(sum(signed), count * NANO)}
        differences = [abs(x["square_nominal"]) - abs(x["linear_nominal"]) for x in items]
        summary["square_vs_linear_nominal"] = {"wins": sum(x < 0 for x in differences),
                                              "losses": sum(x > 0 for x in differences),
                                              "ties": sum(x == 0 for x in differences)}
        statistics.setdefault(group, {})[str(seconds)] = summary
    return statistics


def study(plan, pin, source):
    rows, fits = [], []
    with localcontext() as ctx:
        ctx.prec = 48
        raw = traces(source)
        roles = list(product(plan["models"], plan["cell_indices"], plan["ambient_C"]))
        need(set(raw) == {(*r, rate) for r in roles for rate in (1, 3)}, "complete matched thermal design")
        for model, cell, ambient in roles:
            low, high = (raw[model, cell, ambient, rate] for rate in (1, 3))
            card = fit(low, ambient, plan["calibration_step_s"], plan["tau_s"])
            ratio = high.first_current / low.first_current
            factor = {"constant_source": D(1), "linear_nominal": D(3), "square_nominal": D(9),
                      "linear_measured": ratio, "square_measured": ratio ** 2}
            initial = high.temperature[0]
            unit = card["source_K_per_s"]
            identity = {"model": model, "cell": cell, "ambient_C": ambient}
            fits.append({**identity, **card, "first_current_ratio": ratio,
                         "origin_1C_nK": quantized(low.temperature[0]), "origin_3C_nK": quantized(initial)})
            for t in plan["score_s"]:
                predicted = {name: quantized(estimate(initial, ambient, t, card["tau_s"], unit * f))
                             for name, f in factor.items()}
                predicted["persistence"] = quantized(initial)
                rows.append({**identity, "elapsed_s": t, "observed_nK": quantized(high.at(t)),
                             "forecasts_nK": predicted})
    scores = score(rows)
    endpoint = str(plan["primary_s"])
    contrast = {}
    for name, groups in scores.items():
        m = groups[endpoint]["arms"]
        contrast[name] = m["square_nominal"]["MAE_K"] - m["linear_nominal"]["MAE_K"]
    return {"study": plan["study"], "freeze_sha256": pin, "source_samples": source["samples"],
            "source_traces": source["workbooks"], "fits": fits, "rows": rows, "scores": scores,
            "primary": {"time_s": plan["primary_s"], "square_minus_linear_MAE_K": contrast,
                        "criterion_met": all(d < 0 for key, d in contrast.items() if key != "pooled")}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("freeze", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    args = cli.parse_args()
    plan = load(HERE / "protocol.json")
    source = bind(plan)
    freeze = HERE / "freeze.json"
    baseline = {"study": plan["study"], "frozen_before_first_thermal_fit": True,
                "files_sha256": {name: sha(HERE / name) for name in FROZEN}}
    if args.mode == "freeze":
        with freeze.open("xb") as stream:
            stream.write(serialized(baseline))
        print(sha(freeze))
        return
    pin = args.freeze_sha256
    need(sha(freeze) == pin and load(freeze) == baseline, "external pin and unchanged protocol")
    out = HERE / "results"
    if args.mode == "capture":
        out.mkdir()

    def save(name, record):
        path, value = out / name, serialized(record)
        if args.mode == "capture":
            with path.open("xb") as stream:
                stream.write(value)
        else:
            need(path.read_bytes() == value, f"byte-identical replay {name}")

    save("first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    study_data = study(plan, pin, source)
    save("study.json", study_data)
    print(json.dumps({"status": "PASS", "pairs": len(study_data["fits"]), "rows": len(study_data["rows"]),
                      "criterion_met": study_data["primary"]["criterion_met"], "study_sha256": sha(out / "study.json")}))


if __name__ == "__main__":
    main()
