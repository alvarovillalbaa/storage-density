"""Export and audit the Hakadi terminal discharge windows."""

import argparse
from fractions import Fraction as Q
from itertools import accumulate
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hakadi-sodium-voltage-window-v1")
RECEIPT = OWNER / "docs/results/2026/11-28/hakadi-sodium-voltage-window-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import study
from audit import Slice
from study import SCALE, claim, digest, encoded, load, require


def bind():
    plan = load(HERE / "protocol.json")
    receipt_pin = plan["predecessor_receipt_sha256"]
    require(digest(RECEIPT) == receipt_pin, "pinned Hakadi source receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS"
            and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified predecessor bytes")
    parent, roles, frozen = study.bind()
    require(frozen == load(PARENT / "freeze.json")
            and 1000*Q(parent["threshold_sensitivity_V"]) == plan["threshold_halfwidth_mV"],
            "same source definition and voltage sensitivity")
    method = {"artifact": plan["artifact"], "predecessor": parent["study"],
              "predecessor_receipt_sha256": receipt_pin,
              "source_extract_sha256": parent["source_extract_sha256"],
              "files_sha256": {p: digest(HERE / p) for p in ("README.md", "protocol.json", "exchange.py")}}
    return plan, parent, roles, method


def levels(plan):
    a, b, step = plan["cutoffs_mV"]
    require(0 < plan["threshold_halfwidth_mV"] < a < b and step > 0 and (b-a) % step == 0,
            "valid closed positive voltage grid")
    return range(a, b+1, step)


def power_floor(trace, prefix, cutoff):
    value = cutoff*SCALE
    j = trace.endpoint(value)
    require(j is not None and j > 0, "observed first contact after opening")
    _, a, ia = trace.points[j-1]
    _, b, ib = trace.points[j]
    contact = ia+(ib-ia)*(a-value)/(a-b)
    return cutoff*min(prefix[j-1], contact)/SCALE


def producer_rows(plan, samples):
    trace = study.reconstruct([(t*(SCALE//1000), v*(SCALE//10000), i*(SCALE//10000)) for t, v, i in samples])
    prefix = list(accumulate((i for _, _, i in trace.points), min))
    radius = Q(plan["threshold_halfwidth_mV"], 1000)
    for level in levels(plan):
        cutoff = Q(level, 1000)
        p = power_floor(trace, prefix, cutoff)
        pband = [power_floor(trace, prefix, c) for c in (cutoff-radius, cutoff+radius)]
        work = trace.stop(cutoff*SCALE)[1]
        _, band = trace.stop_bounds(cutoff*SCALE, radius*SCALE)
        require(0 < band[0] <= work <= band[1] and 0 < pband[0] <= p <= pband[1],
                "observed and nonzero terminal window")
        yield [level, work, p, list(band), pband]


def literal_rows(plan, samples):
    """Scan all cutoff contacts in time order and integrate with the literal reader."""
    trace = Slice(samples)
    radius = plan["threshold_halfwidth_mV"]
    contacts = {}
    j = 0
    lowest = samples[0][2]
    for level in sorted({c+d for c in levels(plan) for d in (-radius, 0, radius)}, reverse=True):
        target = 10*level
        while j < len(samples) and samples[j][1] > target:
            lowest = min(lowest, samples[j][2])
            j += 1
        require(0 < j < len(samples), "independent observed cutoff support")
        _, a, ia = samples[j-1]
        _, b, ib = samples[j]
        f = Q(a-target, a-b)
        current = min(lowest, ia+f*(ib-ia))
        contacts[level] = (trace.partial(j-1, f)[1], Q(level, 10**7)*current,
                           trace.prefix(j-1)[1], trace.prefix(j)[1])
    for c in levels(plan):
        work, power, _, _ = contacts[c]
        early, late = contacts[c+radius], contacts[c-radius]
        yield [c, work, power, [early[2], late[3]], [late[1], early[1]]]


def compute(plan, parent, roles, marker, row_builder):
    data = study.points(parent, roles)
    traces = [{"cell": row["cell"], "rate_label_C": row["label_rate_C"], "source": row["name"],
               "samples": row["samples"], "windows": list(row_builder(plan, data[row["name"]]))} for row in roles]
    return {**marker, "units": plan["units"], "threshold_halfwidth_mV": plan["threshold_halfwidth_mV"],
            "fields": ["cutoff_mV", "nominal_work_Wh", "nominal_power_floor_W", "work_band_Wh", "power_floor_band_W"],
            "traces": traces, "scope": plan["scope"]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--artifact-sha256")
    args = cli.parse_args()
    plan, parent, roles, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh terminal window exchange")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(args.freeze_sha256 == digest(FREEZE) and load(FREEZE) == method, "pinned terminal window freeze")
    marker = {"artifact": plan["artifact"], "freeze_sha256": args.freeze_sha256,
              "predecessor": method["predecessor"], "source_extract_sha256": method["source_extract_sha256"]}
    first, payload = OUT / "first-attempt.json", OUT / "terminal-windows.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(digest(payload) == args.artifact_sha256 and load(first) == marker, "pinned first exchange bytes")
    reader = literal_rows if args.action == "audit" else producer_rows
    result = compute(plan, parent, roles, marker, reader)
    if args.action == "capture":
        claim(payload, result)
    else:
        require(payload.read_bytes() == encoded(result), "same terminal window payload")
    print(encoded({"status": "PASS", "action": args.action, "artifact_sha256": digest(payload),
                   "windows_checked": sum(len(t["windows"]) for t in result["traces"]),
                   "source_rows": sum(t["samples"] for t in result["traces"])}).decode(), end="")


if __name__ == "__main__":
    main()
