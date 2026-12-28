"""Reconstruct all endpoints with an independent Decimal first-contact solver."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import gzip
from itertools import pairwise
import json

from run import HERE, OWNER, need, read, replay_input


def decimal_fraction(value):
    number = Q(value)
    return D(number.numerator) / D(number.denominator)


def traces_from_source(plan):
    source = (OWNER / plan["source_freeze"]).parent
    spec = json.loads((source / "protocol.json").read_bytes(), parse_float=D)
    traces = defaultdict(list)
    with gzip.open(source / "step5.csv.gz", "rt", encoding="ascii") as stream:
        csv_rows = csv.reader(stream)
        need(next(csv_rows) == ["workbook", "step_s", "voltage_v", "current_a", "surface_c"], "independent input columns")
        for name, t, v, i, surface in csv_rows:
            traces[name].append((D(t), D(v), -D(i), D(surface)))
    return traces, spec


def root_linear(trace, function):
    previous = None
    for j, row in enumerate(trace):
        level = function(j, row)
        if level <= 0:
            return (j, D(0) if j == 0 else previous / (previous-level))
        previous = level
    return None


def root_power(trace, offset, watts_floor):
    for j, (_, v, i, _) in enumerate(trace):
        gap = (v+offset)*i-watts_floor
        if gap > 0:
            continue
        if j == 0:
            return 0, D(0)
        if gap == 0:
            return j, D(1)
        _, v0, i0, _ = trace[j-1]
        dv, di = v-v0, i-i0
        v0 += offset
        c = v0*i0-watts_floor
        b = dv*i0+di*v0
        a = dv*di
        root = 2*c / ((b*b-4*a*c).sqrt()-b)
        need(0 < root < 1, "independent power contact in segment")
        return j, root
    return None


def interval_work(t, l_v, l_i, r_v, r_i, mass):
    return t * (2*l_v*l_i + l_i*r_v + r_i*l_v + 2*r_i*r_v) / (21600*mass)


def elapsed(trace, event):
    j, fraction = event
    if j == 0:
        return D(0)
    start = trace[j-1][0]
    return (start - trace[0][0]) + (trace[j][0] - start)*fraction


def output_at(trace, event, full_works, offset, mass):
    j, fraction = event
    if j == 0:
        return D(0), D(0)
    t0, v0, i0, _ = trace[j-1]
    t1, v1, i1, _ = trace[j]
    h = (t1-t0)*fraction
    voltage = v0+offset
    work = interval_work(h, voltage, i0, voltage+(v1-v0)*fraction, i0+(i1-i0)*fraction, mass)
    return elapsed(trace, event), full_works[j-1]+work


def event_check(raw, exact, tolerance, width):
    if exact is None:
        need(raw is None, "no unobserved contact invented")
        return
    need(raw is not None and raw[0] == exact[0], "independent first contact sample")
    lo, hi = map(decimal_fraction, raw[1:])
    need(0 <= lo <= hi <= 1 and lo-tolerance <= exact[1] <= hi+tolerance and hi-lo <= width,
         "independent first contact fraction")


def display_check(box, value, scale, slack):
    lo, hi = box
    need(0 <= lo <= hi <= lo+2 and D(lo)/scale-slack <= value <= D(hi)/scale+slack,
         "rounded service time or work does not enclose independent integral")


def check_trace(plan, name, trace, record, mass, parent, parent_indices):
    scale = plan["display_units_per_second_or_Wh_per_kg"]
    tol = D("1e-60")
    width = D(1)/D(2)**plan["power_event_bisection_steps"]+tol
    offsets = list(map(D, plan["voltage_offsets_V"]))
    vlimit = D(plan["cutoff_V"])
    error = D(plan["independent_surface_reading_error_bound_K"])
    reconstructed = {}
    full_works = []
    voltages = []
    for i, offset in enumerate(offsets):
        v_event = root_linear(trace, lambda _, row: row[1]+offset-vlimit)
        event_check(record["voltage_events"][i], v_event, tol, tol)
        voltages.append(v_event)
        prefix = [D(0)]
        for a, b in pairwise(trace):
            prefix.append(prefix[-1]+interval_work(b[0]-a[0], a[1]+offset, a[2], b[1]+offset, b[2], mass))
        full_works.append(prefix)
    thermal = {}
    for budget in plan["surface_rise_budgets_K"]:
        tag = str(budget)
        events = [None]*3
        if budget is not None:
            for i, shift in enumerate((error, D(0), -error)):
                baseline = trace[0][3] - shift
                events[i] = root_linear(trace, lambda j, row: D(budget) if j == 0 else D(budget)+baseline-row[3]-shift)
        for raw, exact in zip(record["surface_events"][tag], events, strict=True):
            event_check(raw, exact, tol, tol)
        thermal[tag] = events

    max_time_error = max_energy_error = D(0)
    for floor in plan["power_floors_W_per_kg"]:
        tag = str(floor)
        p_events = [root_power(trace, offset, D(floor)*mass) for offset in offsets]
        need(len(record["power_events"][tag]) == 3, "three electrical corners")
        for raw, event in zip(record["power_events"][tag], p_events, strict=True):
            event_check(raw, event, tol, width)

        def evaluate(i, rise_event):
            events = {"voltage": voltages[i], "power": p_events[i], "rise": rise_event}
            observed = {k: v for k, v in events.items() if v is not None}
            name, event = min(observed.items(), key=lambda pair: elapsed(trace, pair[1]))
            t, e = output_at(trace, event, full_works[i], offsets[i], mass)
            return t, e, name

        base = [evaluate(i, None) for i in range(3)]
        for i, (t, e, _) in enumerate(base):
            old_t, old_e = parent["cases"][name][i][parent_indices[floor]]
            max_time_error = max(max_time_error, abs(t-decimal_fraction(old_t)))
            max_energy_error = max(max_energy_error, abs(e-decimal_fraction(old_e)))
        for budget, events in thermal.items():
            reconstructed[tag, budget] = []
            for arm, event in enumerate(events):
                t, e, limiting = evaluate(arm, event)
                row = record["roles"][tag][budget][arm]
                display_check(row["duration"], t, scale, tol)
                display_check(row["work"], e, scale, tol)
                candidates = row["first_limit_candidates"]
                boxes = {"voltage": record["voltage_events"][arm], "power": record["power_events"][tag][arm],
                         "rise": record["surface_events"][budget][arm]}
                times = {key: [elapsed(trace, (raw[0], decimal_fraction(f))) for f in raw[1:]]
                         for key, raw in boxes.items() if raw is not None}
                first_upper = min(hi for _, hi in times.values())
                need(limiting in candidates and candidates == sorted(key for key, (lo, _) in times.items() if lo <= first_upper),
                     "first limit candidates")
                reconstructed[tag, budget].append(t)
            if budget != "None":
                low_loss = base[0][1] - evaluate(0, events[2])[1]
                high_loss = base[2][1] - evaluate(2, events[0])[1]
                lo, hi = record["thermal_loss"][tag][budget]
                slack = D(2)/scale
                need(0 <= lo <= hi and D(lo)/scale-tol <= low_loss < D(lo)/scale+slack
                     and D(hi)/scale-slack < high_loss <= D(hi)/scale+tol,
                     "mixed-corner sharp thermal loss")
    return reconstructed, max_time_error, max_energy_error


def audit(plan, result, pin):
    with localcontext() as context:
        context.prec = 76
        need(result["study"] == plan["study"] and result["freeze_sha256"] == pin, "study identity")
        need(result["display_scale"] == plan["display_units_per_second_or_Wh_per_kg"] and
             result["arm_order"] == ["adverse", "nominal", "favorable"], "result units and arm roles")
        traces, spec = traces_from_source(plan)
        trace_results = result["traces"]
        need(set(traces) == set(trace_results), "all audited traces")
        parent = read(OWNER / plan["power_result"])
        indices = {floor: parent["power_floors_W_per_kg"].index(floor) for floor in plan["power_floors_W_per_kg"]}
        groups = defaultdict(lambda: defaultdict(dict))
        max_time = max_energy = D(0)
        for name, trace in traces.items():
            model, cell, rate, chamber = name.removesuffix("degC.xlsx").split("_")
            mass = spec["models"][model]["listed_mass_kg"]
            reconstructed, dt, de = check_trace(plan, name, trace, trace_results[name], mass, parent, indices)
            groups[int(chamber), model][cell][rate] = (reconstructed, trace_results[name])
            max_time, max_energy = max(max_time, dt), max(max_energy, de)

        need(max_time < D("1e-8") and max_energy < D("1e-8"), "electrical-only parent replays")
        expected = plan["expected_observations"]
        need(result["counts"] == expected and sum(map(len, traces.values())) == expected["samples"] and
             len(traces) == expected["traces"] and sum(len(cells) for (temp, _), cells in groups.items() if temp == 5) ==
             expected["physical_cells"], "independent sample and specimen denominator")

        scale = result["display_scale"]
        for (temp, model), cells in groups.items():
            need(len(cells) == 6 and all(set(rates) == {"1C", "3C"} for rates in cells.values()), "recorded current options")
            group = result["summary"][str(temp)][model]
            for floor in map(str, plan["power_floors_W_per_kg"]):
                for budget in map(str, plan["surface_rise_budgets_K"]):
                    for arm, stored in enumerate(group[floor][budget]):
                        observed = []
                        bounds = []
                        for options in cells.values():
                            a, b = options["1C"], options["3C"]
                            observed.append(max(option[0][floor, budget][arm] for option in (a, b)))
                            ea, eb = (option[1]["roles"][floor][budget][arm]["duration"] for option in (a, b))
                            bounds.append([max(ea[0], eb[0]), max(ea[1], eb[1])])
                        display_check(stored["all_six_duration"], min(observed), scale, D("1e-60"))
                        need(stored["all_six_duration"] == [min(v[0] for v in bounds), min(v[1] for v in bounds)],
                             "all-six duration certificate")
                        for d in plan["report_service_durations_s"]:
                            low, high = stored["dwell_counts"][str(d)]
                            count = sum(t+D("1e-60") >= d for t in observed)
                            need(low <= count <= high and [low, high] ==
                                 [sum(v[0] >= d*scale for v in bounds), sum(v[1] >= d*scale for v in bounds)],
                                 "independent dwell count")
        cardinality = len(traces)*len(plan["power_floors_W_per_kg"])
        return {"joint_trace_arms": cardinality*len(plan["surface_rise_budgets_K"])*3,
                "electrical_parent_controls": cardinality*3, "sharp_loss_intervals": cardinality*2,
                "maximum_parent_time_error_s": str(max_time), "maximum_parent_work_error_Wh_per_kg": str(max_energy)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(audit(read(HERE / "protocol.json"), replay_input(read(HERE / "protocol.json"),
                                                                      args.freeze_sha256, args.study_sha256),
                           args.freeze_sha256), sort_keys=True))
