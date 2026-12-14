"""Freeze and reproduce the Stanford early-temperature update study."""

import argparse
from collections import Counter, defaultdict
from decimal import localcontext
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from thermal_anchor import NANO, exclusion, propagate

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = "successors/stanford-thermal-scaling-v1/results/study.json"
RECEIPT = OWNER / "docs/results/2026/11-26/stanford-thermal-scaling-verification.json"
FROZEN = ("README.md", "protocol.json", "thermal_anchor.py", "study.py", "audit.py", "tests/test_anchor.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def save(path, content, replay=False):
    value = (json.dumps(content, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()
    if replay:
        if path.read_bytes() != value:
            raise ValueError(f"replay mismatch: {path}")
        return
    with path.open("xb") as stream:
        stream.write(value)


def read_parent(protocol):
    if digest(RECEIPT) != protocol["parent_receipt_sha256"]:
        raise ValueError("parent receipt differs from the pinned source")
    receipt = load(RECEIPT)
    if receipt["source"]["doi"] != protocol["dataset_doi"] or digest(OWNER / PARENT) != receipt["files_sha256"][PARENT]:
        raise ValueError("parent results differ from the evidenced source")
    data = load(OWNER / PARENT)
    if data["study"] != receipt["study"]:
        raise ValueError("unexpected parent study version")
    return data


def role(row):
    return tuple(row[key] for key in ("model", "cell", "ambient_C"))


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        window = f'{row["anchor_s"]}/{row["target_s"]}'
        for group in ("pooled", f'{row["model"]}/{row["ambient_C"]}'):
            groups[window, group].append(row)
    result = {}
    for (window, group), items in groups.items():
        scores = {}
        for name in items[0]["forecast_nK"]:
            errors = [r["forecast_nK"][name] - r["observed_nK"] for r in items]
            scores[name] = {"MAE_K": Fraction(sum(map(abs, errors)), len(errors) * NANO),
                            "bias_K": Fraction(sum(errors), len(errors) * NANO)}
        counts = {key: dict(Counter(r["exclusion"][key]["direction"] for r in items))
                  for key in items[0]["exclusion"]}
        result.setdefault(window, {})[group] = {"pairs": len(items), "scores": scores, "exclusion": counts}
    return result


def analyze(protocol, parent, pin):
    items = list(product(("LFP", "NCA", "NMC"), range(1, 7), (5, 25)))
    records = {(*role(r), r["elapsed_s"]): r for r in parent["rows"]}
    fits = {role(r): r for r in parent["fits"]}
    required = {(*r, seconds) for r, seconds in product(items, set(protocol["anchors_s"] + protocol["targets_s"]))}
    if set(fits) != set(items) or required - records.keys() or len(fits) != len(parent["fits"]) or len(records) != len(parent["rows"]):
        raise ValueError("expected distinct parent roles with complete anchor and target times")
    rows = []
    with localcontext() as ctx:
        ctx.prec = 48
        for identity, anchor_s, target_s in product(items, protocol["anchors_s"], protocol["targets_s"]):
            model, cell, ambient = identity
            fit = fits[identity]
            first = fit["origin_3C_nK"]
            anchor = records[*identity, anchor_s]["observed_nK"]
            target = records[*identity, target_s]
            observed = target["observed_nK"]
            forecasts = {"anchored": propagate(first, anchor, ambient * NANO, anchor_s, target_s, fit["tau_s"]),
                         "anchored_no_exchange": propagate(first, anchor, ambient * NANO, anchor_s, target_s, None),
                         "anchor_persistence": anchor,
                         "inherited_quadratic": target["forecasts_nK"]["square_nominal"]}
            bounds = {}
            n, remainder = divmod(target_s, anchor_s)
            if not remainder:
                for error in protocol["independent_sample_error_K"]:
                    d = Fraction(error) * NANO
                    direction, gap = exclusion(first, anchor, observed, n, d)
                    bounds[error] = {"direction": direction, "gap_nK": int(gap)}
            rows.append({"model": model, "cell": cell, "ambient_C": ambient, "anchor_s": anchor_s,
                         "target_s": target_s, "origin_nK": first, "anchor_nK": anchor, "observed_nK": observed,
                         "tau_s": fit["tau_s"], "forecast_nK": forecasts, "exclusion": bounds})

    stats = summarize(rows)
    primary = f'{protocol["primary_anchor_s"]}/{protocol["primary_target_s"]}'
    tests = {}
    for group, data in stats[primary].items():
        scores = data["scores"]
        tests[group] = all(scores["anchored"]["MAE_K"] < scores[name]["MAE_K"]
                           for name in ("anchor_persistence", "inherited_quadratic"))
    return {"study": protocol["study"], "freeze_sha256": pin, "parent_result_sha256": digest(OWNER / PARENT),
            "rows": rows, "summaries": stats, "primary": {"window_s": primary, "wins_both": tests,
            "criterion_met": all(passed for group, passed in tests.items() if group != "pooled")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    protocol = load(HERE / "protocol.json")
    parent = read_parent(protocol)
    freeze = HERE / "freeze.json"
    manifest = {"study": protocol["study"], "frozen_before_first_anchor_comparison": True,
                "files_sha256": {name: digest(HERE / name) for name in FROZEN}}
    if args.mode == "freeze":
        save(freeze, manifest)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    if pin != digest(freeze) or load(freeze) != manifest:
        raise ValueError("external freeze pin and unchanged study files are required")
    replay = args.mode == "replay"
    out = HERE / "results"
    if not replay:
        out.mkdir()
    save(out / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin}, replay)
    study = analyze(protocol, parent, pin)
    save(out / "study.json", study, replay)
    print(json.dumps({"status": "PASS", "rows": len(study["rows"]), "criterion_met": study["primary"]["criterion_met"],
                      "study_sha256": digest(out / "study.json")}))


if __name__ == "__main__":
    main()
