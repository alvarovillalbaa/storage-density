"""Find the worst initial-charge allowance over the whole cutoff domain."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.with_name("hakadi-initial-charge-v1")))
import run_alignment as parent
from run_alignment import MODES, claim, digest, encoded, load, prior, require
from audit_alignment import Quadrature, first_hits, read_samples

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_uniform.py")


def bind():
    protocol = load(HERE / "protocol.json")
    plan, cutoff, source, roles, old, parent_freeze = parent.bind()
    marker = parent.admit(parent_freeze, protocol["parent_freeze_sha256"])
    parent.recorded(marker, protocol["parent_study_sha256"])
    frozen = {"study": protocol["study"], "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return protocol, (plan, cutoff, source, roles), frozen


def compute(plan, cutoff, source, roles, marker):
    samples = prior.points(source, roles)
    unit = prior.SCALE
    traces = {(r["cell"], r["label_rate_C"]): prior.reconstruct([
        (t * (unit // 1000), v * (unit // 10000), i * (unit // 10000)) for t, v, i in samples[r["name"]]]) for r in roles}
    maximum = plan["maximum_shift_uAh"]
    rows = []
    for cell in source["cell_ids"]:
        pair = parent.Pair(tuple(traces[cell, rate] for rate in source["label_rates_C"]), cutoff, Q(maximum, 10**6))
        a, b = pair.indices
        for mode in MODES:
            if mode == "shared":
                supports = [(max(pair.start, min(pair.end, t)), t, t) for t in range(pair.lo, pair.end + pair.radius + 1)]
            else:
                supports = [(t, t + pair.radius, t - pair.radius) for t in range(pair.start, pair.end + 1)]
            best, nominal, x, y = min((pair.prefix[0][max(0, a[x - pair.lo] - 1)][1] - pair.prefix[1][b[y - pair.lo]][1], t, x, y)
                                      for t, x, y in supports)
            require(best > 0, "zero-start-shift guarantee across the full domain")

            def safe(shift):
                low, high = pair.traces[0].at_charge(Q(shift, 10**6), pair.bits)
                require(best > high or best <= low, "directed sign determination at the allowance")
                return best > high

            left, right = 0, maximum
            require(not safe(right), "registered range includes a reversal of total work ordering")
            while right - left > 1:
                mid = (left + right) // 2
                if safe(mid):
                    left = mid
                else:
                    right = mid
            rows.append({"cell": cell, "mode": mode, "unshifted_minimum_loss_Wh": best,
                         "nominal_cutoff_ticks": nominal, "effective_cutoffs_ticks": [x, y],
                         "guarantee_through_uAh": left, "failure_witness_uAh": right})
    return marker | {"status": "PASS", "rows": rows,
                     "both_guaranteed_through_uAh": {mode: min(row["guarantee_through_uAh"] for row in rows if row["mode"] == mode)
                                                    for mode in MODES}}


def audit(plan, cutoff, source, roles, saved, marker):
    require(saved["status"] == "PASS" and all(saved[k] == v for k, v in marker.items()), "same registered proof")
    raw = read_samples(roles, source)
    traces = {(r["cell"], r["label_rate_C"]): Quadrature(raw[r["name"]]) for r in roles}
    start, stop = cutoff["nominal_cutoff_ticks"]
    radius = cutoff["offset_radius_ticks"]
    bottom, top = start - radius, stop + radius
    coverage = 0
    roles = [(cell, mode) for cell in source["cell_ids"] for mode in MODES]
    for (cell, mode), row in zip(roles, saved["rows"], strict=True):
        require((row["cell"], row["mode"]) == (cell, mode), "same specimen and cutoff coupling")
        aa, bb = (traces[cell, rate] for rate in source["label_rates_C"])
        av, bv = (first_hits(tr.samples, bottom, top) for tr in (aa, bb))

        def gap(x, y):
            return aa.prefix(max(0, av[x - bottom] - 1))[1] - bb.prefix(bv[y - bottom])[1]

        grid = range(bottom, top + 1) if mode == "shared" else range(start, stop + 1)
        pairs = [(v, v) if mode == "shared" else (v + radius, v - radius) for v in grid]
        best = min(gap(x, y) for x, y in pairs)
        coverage += len(pairs)
        v, (x, y) = row["nominal_cutoff_ticks"], row["effective_cutoffs_ticks"]
        require(start <= v <= stop and abs(v - x) <= radius and abs(v - y) <= radius and (x, y) in pairs and
                gap(x, y) == Q(row["unshifted_minimum_loss_Wh"]) == best, "attained minimum over all cutoff intervals")
        low, high = row["guarantee_through_uAh"], row["failure_witness_uAh"]
        require(high == low + 1 <= plan["maximum_shift_uAh"] and best > aa.at_charge(Q(low, 10**6))[1] and
                best <= aa.at_charge(Q(high, 10**6))[0], "independent uniform safe and failure shift endpoints")
    for mode in MODES:
        expected = min(q["guarantee_through_uAh"] for q in saved["rows"] if q["mode"] == mode)
        require(saved["both_guaranteed_through_uAh"][mode] == expected, "same common package of guarantees")
    return {"status": "PASS", "uniform_limits_checked": 4, "effective_or_nominal_cutoff_roles_checked": coverage,
            "source_samples": sum(map(len, raw.values()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    protocol, inputs, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        raise SystemExit(0)
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "externally pinned uniform-limit method")
    marker = {"study": protocol["study"], "freeze_sha256": args.freeze_sha256,
              "parent_study_sha256": protocol["parent_study_sha256"], "exclusive_first_capture": True}
    outcome = OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(outcome, compute(*inputs, marker))
        print(digest(outcome))
        raise SystemExit(0)
    require(load(OUT / "first-attempt.json") == marker and digest(outcome) == args.study_sha256, "externally pinned uniform-limit capture")
    if args.action == "replay":
        require(encoded(compute(*inputs, marker)) == outcome.read_bytes(), "byte-identical uniform-limit replay")
        print(digest(outcome))
    else:
        result = audit(*inputs, load(outcome), marker)
        sys.stdout.buffer.write(encoded(result | {"study_sha256": args.study_sha256, "freeze_sha256": args.freeze_sha256}))
