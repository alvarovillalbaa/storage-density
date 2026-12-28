"""Independently reconstruct each stage voltage, censoring and work in Decimal."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from gzip import open as open_gzip
from itertools import groupby
import json

from study import HERE, PARENT, bind, import_path, load, require


def raw_cells(source, reference):
    trains = defaultdict(dict)
    count = 0
    with open_gzip(source, "rt", encoding="ascii", newline="") as handle:
        for workbook, rows in groupby(csv.DictReader(handle), lambda r: r["workbook"]):
            label, cell, rate, temp = workbook.removesuffix(".xlsx").split("_")
            key = label, int(temp.removesuffix("degC")), int(rate.removesuffix("C"))
            cell = int(cell.removeprefix("k"))
            require(cell not in trains[key], "distinct actual archive cell")
            values = [tuple(D(row[c]) for c in ("step_s", "voltage_v", "current_a")) for row in rows]
            count += len(values)
            trains[key][cell] = reference.Trace(values)
    require(count == 154170 and len(trains) == 12 and all(set(t) == set(range(1, 7)) for t in trains.values()), "exact source roster")
    return trains


def segments(traces, cuts, bypass):
    stages = []
    if not bypass and D(0) in cuts.values():
        return stages, "first_cell", D(0)
    censor = min((trace.q[-1] for k, trace in traces.items() if cuts[k] is None), default=D("Infinity"))
    trips = sorted(set(c for c in cuts.values() if c is not None and 0 < c < censor))
    finish = trips[:1] if not bypass and trips else trips
    if censor.is_finite() and (bypass or not finish):
        finish = [*finish, censor]
    edges = (D(0), *finish)
    for a, b in zip(edges, edges[1:]):
        ids = tuple(sorted(k for k, q in cuts.items() if not bypass or q is None or q > a))
        support = sorted({x for k in ids for x in traces[k].q if a < x < b} | {a, b})
        data = [(q, sum(traces[k].at(q) for k in ids)) for q in support]
        stages.append((ids, data))
    reason = "right_censored" if edges[-1] == censor else "all_cells_removed" if bypass else "first_cell"
    return stages, reason, edges[-1]


def replay(shape, traces, floor, drop, tolerance):
    stages, reason, ending = shape
    seen = []
    raw = loss = D(0)
    last = None
    for ids, path in stages:
        correction = (len(traces)-len(ids)) * drop
        threshold = floor + correction
        begin = path[0][0]
        q, v = path[-1]
        stopped = False
        if path[0][1] <= threshold + tolerance:
            q, v = path[0]
            reason, stopped = "bus_at_stage_start", True
        else:
            for (a, x), (b, y) in zip(path, path[1:]):
                if y <= threshold + tolerance:
                    q = min(b, a + (b-a) * (x-threshold)/(x-y))
                    v = x + (y-x)*(q-a)/(b-a)
                    reason, stopped = "bus_crossing", True
                    break
        amount = sum(traces[k].work(q) - traces[k].work(begin) for k in ids)
        dissipation = correction*(q-begin)
        seen.append((ids, begin, q, amount, dissipation))
        raw += amount
        loss += dissipation
        last = v-correction
        if stopped:
            ending = q
            break
    return reason, ending, raw, loss, raw-loss, last, seen


def reconcile(saved, expected, reference):
    status, end, raw, loss, net, voltage, segments = expected
    match = reference.match
    require(saved["status"] == status and len(saved["segments"]) == len(segments), "correct event classifications")
    for name, value in (("through_Ah", end), ("input_work_Wh", raw), ("drop_loss_Wh", loss), ("net_work_Wh", net), ("final_stage_voltage_V", voltage)):
        match(saved[name], value, name)
    for item, (ids, begin, stop, energy, dissipated) in zip(saved["segments"], segments, strict=True):
        require(tuple(item["active_cells"]) == ids, "correct ordered active-cell set")
        for k, n in (("from_Ah", begin), ("through_Ah", stop), ("raw_work_Wh", energy), ("drop_loss_Wh", dissipated)):
            match(item[k], n, k)
    return len(segments)


def main():
    plan = load(HERE / "protocol.json")
    series, _, upstream = bind(plan)
    data = load(HERE / "results/study.json")
    reference = import_path("independent_stanford_series_reader", PARENT / "audit-v1.0.1.py")
    eps = reference.EPS
    require(reference.SOURCE == series.RAW, "same frozen raw CSV")
    arms = steps = pairs = 0
    collected = defaultdict(list)
    with localcontext() as ctx:
        ctx.prec = 72
        roster = raw_cells(reference.SOURCE, reference)
        for source, case in zip(upstream["cases"], data["cases"], strict=True):
            identity = case["model"], case["ambient_C"], case["rate_C"]
            require(identity == (source["model"], source["ambient_C"], source["label_rate_C"]) and
                    case["cell_floor_V"] == source["cutoff_V"], "same complete case identity")
            d = Q(case["cell_floor_V"])
            traces = roster[identity]
            cuts = {n: reference.first_below(zip(c.q, c.v), D(d.numerator)/D(d.denominator))[1] for n, c in traces.items()}
            for n, stop in cuts.items():
                reference.match(source["individual_endpoints"][str(n)]["stop_Ah"], stop, "raw individual trip")
            fixed, bypassed = (segments(traces, cuts, enabled) for enabled in (False, True))
            denominator = case["standalone_usable_Wh"]
            standalone = None if None in cuts.values() else sum(traces[n].work(stop) for n, stop in cuts.items())
            reference.match(denominator, standalone, "reconstructed independently usable work")
            for drop, boundary in case["strict_gain_floor_supremum_V"].items():
                candidate = next(((ids, wave) for ids, wave in bypassed[0] if wave[0][0] == fixed[2]), None)
                expect = None
                if fixed[1] == "first_cell" and candidate is not None:
                    ids, wave = candidate
                    expect = min(wave[0][1] - (len(traces)-len(ids))*D(drop),
                                 min((v for _, track in fixed[0] for _, v in track), default=D("Infinity")))
                reference.match(boundary, expect, "sharp onset floor")
            for floor, row in case["bus_floors_V"].items():
                base = replay(fixed, traces, D(floor), D(0), eps)
                steps += reconcile(row["fixed"], base, reference)
                arms += 1
                for drop, arm in row["bypass_drop_V"].items():
                    candidate = replay(bypassed, traces, D(floor), D(drop), eps)
                    steps += reconcile(arm, candidate, reference)
                    gain = candidate[4]-base[4]
                    reference.match(arm["incremental_work_Wh"], gain, "independent delivered energy gain")
                    ratio = None if standalone is None or abs(standalone-base[4]) <= eps else gain/(standalone-base[4])
                    reference.match(arm["available_work_recovery_fraction"], ratio, "independent fraction recovered")
                    collected[d,floor,drop].append(arm)
                    arms += 1
            pairs += 1
    for threshold, cases in data["summary"].items():
        for floor, by_loss in cases.items():
            for drop, card in by_loss.items():
                selected = collected[Q(threshold),floor,drop]
                gains = [Q(x["incremental_work_Wh"]) for x in selected]
                ratios = [Q(x["available_work_recovery_fraction"]) for x in selected if x["available_work_recovery_fraction"] is not None]
                require(card == {"cases": len(gains), "positive_gain": sum(v>0 for v in gains),
                                 "min_incremental_Wh": str(min(gains)), "max_incremental_Wh": str(max(gains)),
                                 "mean_incremental_Wh": str(sum(gains)/len(gains)),
                                 "mean_recovery_fraction": str(sum(ratios)/len(ratios)) if ratios else None,
                                 "cases_with_recovery_denominator": len(ratios),
                                 "stop_counts": Counter(x["status"] for x in selected)}, "all summary metrics")
    print(json.dumps({"status":"PASS", "cases":pairs,"verified_arm_endpoints":arms, "verified_segments":steps,
                      "precision_digits":72, "numeric_tolerance_V_Ah_Wh":str(eps)}))


if __name__ == "__main__":
    main()
