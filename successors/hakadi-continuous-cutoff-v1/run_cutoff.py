"""Reproduce the minimum work of two series traces at exact nominal cutoffs."""

import argparse
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
WORKSPACE = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-series-window-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-series-window-verification.json"
REQUEST = WORKSPACE / "energy-orchestration/successors/solar-hakadi-continuous-cutoff-v1/request.json"
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"
sys.path.insert(0, str(PREVIOUS))
from run_series import SCALE, bind as bind_series, claim, digest, enclosure, encoded, load, require, study


def bind():
    plan = load(HERE / "protocol.json")
    receipt = load(RECEIPT)
    require(plan["series_receipt_sha256"] == digest(RECEIPT)
            and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "pinned series proof")
    parents = {OWNER / name: pin for name, pin in receipt["files_sha256"].items()}
    require(all(digest(p) == h for p, h in parents.items()), "verified series payload")
    inherited, raw_plan, roles, frozen = bind_series()
    require(load(PREVIOUS / "freeze.json") == frozen
            and receipt["freeze_sha256"] == digest(PREVIOUS / "freeze.json"), "pinned first-contact method")
    series = load(PREVIOUS / "results/study.json")
    require(receipt["study_sha256"] == digest(PREVIOUS / "results/study.json")
            and series["freeze_sha256"] == receipt["freeze_sha256"], "same series result")
    req = load(REQUEST)
    require(digest(REQUEST) == plan["sizing_request_sha256"]
            and req["request"] == "en03/solar-hakadi-continuous-cutoff/1.0.0"
            and req["units"] == {"voltage": "V", "work": "AC_deliverable_Wh", "power": "AC_W"}, "pinned sizing request")
    low, high, _ = inherited["cutoffs_mV"]
    require(list(map(Q, req["cutoff_domain_V"])) == [Q(low, 1000), Q(high, 1000)], "same admitted voltage interval")
    require(0 < Q(req["discharge_efficiency"]) <= 1 and Q(req["AC_discharge_W"]) > 0
            and len(req["queries"]) == len(inherited["rate_labels_C"]) * 2
            and all(type(q["strings"]) is int and q["strings"] > 0 and Q(q["required_AC_Wh"]) > 0
                    and q["rate"] in series["rates"] for q in req["queries"]), "supported sizing parameters")
    for name in ("tools/verify_hakadi_continuous_export.py", "tools/verify_hakadi_alignment_export.py"):
        parents[OWNER / name] = digest(OWNER / name)
    parents |= {RECEIPT: digest(RECEIPT), REQUEST: digest(REQUEST)}
    files = ("README.md", "protocol.json", "run_cutoff.py", "audit_cutoff.py")
    method = {"study": plan["study"], "files_sha256": {p: digest(HERE / p) for p in files},
              "binding_sha256": {str(p.relative_to(WORKSPACE)): h for p, h in parents.items()}}
    data = study.points(raw_plan, roles)
    samples = {(str(r["label_rate_C"]), r["cell"]): data[r["name"]] for r in roles}
    return plan, inherited, req, series, samples, method


def curves_for(samples, rate, bits):
    pair = [samples[rate, cell] for cell in (1, 2)]
    curves = [study.reconstruct([(t*(SCALE//1000), v*(SCALE//10000), i*(SCALE//10000)) for t, v, i in xs])
              for xs in pair]
    current = Q(min(i for xs in pair for _, _, i in xs), 10000)
    return curves, [cache(lambda q, t=t: t.at_charge(q, bits)) for t in curves], current


def work_at(curves, work, threshold, shift, tick):
    contacts = [t.stop(threshold * SCALE) for t in curves]
    require(all(row is not None and row[0] > shift for row in contacts), "first contact after every opening")
    directions = []
    for shifts in ((shift, Q(0)), (Q(0), shift)):
        stop = min(q - s for (q, _), s in zip(contacts, shifts))
        lo = hi = Q(0)
        for (q, w), s, at in zip(contacts, shifts, work):
            last_lo, last_hi = (w, w) if stop + s == q else at(stop + s)
            first_lo, first_hi = at(s)
            lo += last_lo - first_hi
            hi += last_hi - first_lo
        directions.append({"shared_charge_Ah": stop, "work_nWh": enclosure((lo, hi), tick)})
    bounds = list(map(min, zip(*(r["work_nWh"] for r in directions), strict=True)))
    return {"minimum_work_nWh": bounds, "directions": directions}


def evaluate(plan, model, req, series, samples, mark):
    low, high = map(Q, req["cutoff_domain_V"])
    power, eta = map(Q, (req["AC_discharge_W"], req["discharge_efficiency"]))
    radius = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    shift = Q(model["maximum_initial_advance_mAh"], 1000)
    tick = Q(model["work_quantum_Wh"])
    results = {}
    for rate, old in series["rates"].items():
        curves, work, current = curves_for(samples, rate, model["charge_inversion_bits"])
        early = [t.stop((high + radius) * SCALE)[0] for t in curves]
        gaps = [t.local_voltage_range(0, shift)[0] - t.local_voltage_range(q, t.prefix_at(len(t.points) - 1)[0])[1]
                for t, q in zip(curves, reversed(early), strict=True)]
        require(min(early) > shift and min(gaps) > 0 and current == Q(old["reference_shared_current_A"]),
                "global charge-advance certificate and same current floor")

        def exact(cutoff):
            return work_at(curves, work, cutoff + radius, shift, tick)

        controls = {}
        for mv in plan["grid_controls_mV"][rate]:
            band = exact(Q(mv, 1000))["minimum_work_nWh"]
            require(band == next(row for row in old["cases"] if row["cutoff_mV"] == mv)["minimum_work_nWh"],
                    "continuous evaluator reproduces grid controls")
            controls[str(mv)] = band

        cases = []
        for q in (r for r in req["queries"] if r["rate"] == rate):
            n, stock = q["strings"], Q(q["required_AC_Wh"])

            def probe(k):
                maximum_power = 2 * current * (high - radius) * eta * k * n
                if maximum_power < power:
                    return {"retained_fraction": k, "status": "power_excluded", "max_AC_W": maximum_power}
                cutoff = max(low, radius + power/(2 * current * eta * k * n))
                value = exact(cutoff)
                wlo, whi = (v * tick * eta * k * n for v in value["minimum_work_nWh"])
                state = "sufficient" if wlo >= stock else "stock_excluded" if whi < stock else "unresolved"
                return {"retained_fraction": k, "status": state, "cutoff_V": cutoff,
                        "guaranteed_stock_band_AC_Wh": [wlo, whi], **value}

            attempts = [probe(Q(1))]
            derating = None
            feasible_cutoff = None
            if q["search_derating"] and attempts[0]["status"] == "sufficient":
                a, b = Q(0), Q(1)
                feasible_cutoff = attempts[0]["cutoff_V"]
                for _ in range(plan["bisection_steps"]):
                    k = (a + b) / 2
                    row = probe(k)
                    attempts.append(row)
                    if row["status"] == "unresolved":
                        break
                    if row["status"] == "sufficient":
                        b = k
                        feasible_cutoff = row["cutoff_V"]
                    else:
                        a = k
                derating = [1-b, 1-a]
            cases.append({"query": q, "probes": attempts, "maximum_common_derating_fraction": derating,
                          "derating_witness_cutoff_V": feasible_cutoff})
        results[rate] = {"reference_shared_current_A": current, "opening_derivative_margins_V": gaps,
                         "grid_controls_nWh": controls, "cases": cases}
    return mark | {"scope": plan["scope"], "request_sha256": digest(REQUEST), "rates": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, model, req, series, samples, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh continuous-cutoff study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned continuous-cutoff method")
    mark = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, mark)
    else:
        require(load(first) == mark and digest(result) == args.study_sha256, "pinned first continuous-cutoff outcome")
    if args.action == "audit":
        from audit_cutoff import audit
        proof = audit(plan, model, req, series, samples, load(result))
        print(encoded(proof | {"study_sha256": args.study_sha256}).decode(), end="")
        return
    result_data = evaluate(plan, model, req, series, samples, mark)
    if args.action == "capture":
        claim(result, result_data)
    else:
        require(result.read_bytes() == encoded(result_data), "byte-identical continuous-cutoff replay")
    print(digest(result))


if __name__ == "__main__":
    main()
