"""Recompute first touches and specimen comparisons from the published decimals."""

from collections import defaultdict
import csv
from decimal import Decimal as D, getcontext
import gzip
from itertools import product
import json
import sys

from run import HERE, SOURCE, digest, power_grid, read, require, verify_freeze, verify_source


def limit(a, b, c):
    """First root of a*x² + b*x + c, with a passing left endpoint."""
    if a == 0:
        return -c / b
    return 2 * c / ((b * b - 4 * a * c).sqrt() - b)


def stop_times(trace, mass, cutoff, offset, floors):
    start, voltage, current = trace[0]
    pending = list(floors)
    stops = []
    voltage += offset
    while pending and (voltage <= cutoff or voltage * current <= mass * pending[-1]):
        stops.append((pending.pop(), (D(0), D(0))))
    cumulative = D(0)
    for end, next_voltage, next_current in trace[1:]:
        if not pending:
            break
        next_voltage += offset
        dv, di = next_voltage - voltage, next_current - current
        elapsed = end - start
        opening_power = voltage * current
        ending_power = next_voltage * next_current
        cross_voltage = next_voltage <= cutoff
        voltage_fraction = (cutoff - voltage) / dv if cross_voltage else D(1)
        while pending and (cross_voltage or ending_power <= mass * pending[-1]):
            floor = pending.pop()
            fraction = voltage_fraction
            if ending_power <= mass * floor:
                power_fraction = limit(dv * di, voltage * di + current * dv, opening_power - mass * floor)
                fraction = min(fraction, power_fraction)
            mid = fraction / 2
            power_mid = (voltage + dv * mid) * (current + di * mid)
            power_end = (voltage + dv * fraction) * (current + di * fraction)
            duration = elapsed * fraction
            energy = cumulative + duration * (opening_power + 4 * power_mid + power_end) / (21600 * mass)
            stops.append((floor, (start - trace[0][0] + duration, energy)))
        power_mid = (voltage + next_voltage) * (current + next_current) / 4
        cumulative += elapsed * (opening_power + 4 * power_mid + ending_power) / (21600 * mass)
        start, voltage, current = end, next_voltage, next_current
    require(not pending, "all thresholds have an observed stop")
    return dict(stops)


def check_summary(expected, groups, floors, margin, tolerance):
    checked_intervals = 0
    for temp, by_temperature in groups.items():
        last = None
        models = sorted(by_temperature)
        for index, floor in enumerate(floors):
            point = {}
            for model, cells in by_temperature.items():
                require(len(cells) == 6, "complete six-specimen set")
                bounds = [cells[cell][floor] for cell in sorted(cells)]
                require(all(len(runs) == 2 for runs in bounds), "one pair per physical specimen")
                by_cell = [list(map(max, zip(*runs))) for runs in bounds]
                lower, nominal, upper = map(sorted, zip(*by_cell))
                point[model] = (lower[0], upper[-1])
                measures = (lower[0], (nominal[2] + nominal[3]) / 2, upper[-1])
                stored = expected[str(temp)]["points"][index][model]
                for key, value in zip(("minimum_lower", "median_nominal", "maximum_upper"), measures):
                    require(abs(D(str(stored[key])) - value) <= tolerance, f"{temp} {floor} {model} {key}")
                require(stored["positive_lower"] == sum(q > 0 for q in lower), "pessimistic coverage")
                require(stored["positive_upper"] == sum(q > 0 for q in upper), "optimistic coverage")
            winners = [[a, b] for a, b in product(models, repeat=2) if a != b
                       and point[a][0] > point[b][1] + margin]
            require(expected[str(temp)]["point_leads"][index] == winners, "point comparison")
            if last is not None:
                require(all(all(current <= previous for current, previous in zip(point[m], last[m]))
                            for m in models), "Decimal envelope monotonicity")
                winners = [[a, b] for a, b in product(models, repeat=2) if a != b
                           and point[a][0] > last[b][1] + margin]
                require(expected[str(temp)]["interval_leads"][index - 1] == winners, "entire interval comparison")
                checked_intervals += len(models) * (len(models) - 1)
            last = point
    return checked_intervals


def audit(plan, pin):
    getcontext().prec = 45
    verify_freeze(plan, pin)
    verify_source(plan)
    source_spec = read(SOURCE / "protocol.json")
    cases = read(HERE / "results/study.json")
    require(cases["freeze_sha256"] == pin and cases["study"] == plan["study"], "result attached to freeze")
    require(read(HERE / "results/first-attempt.json") ==
            {"exclusive": True, "study": plan["study"], "freeze_sha256": pin}, "first capture marker")
    traces = defaultdict(list)
    with gzip.open(SOURCE / "step5.csv.gz", "rt", encoding="ascii", newline="") as stream:
        for row in csv.DictReader(stream):
            traces[row["workbook"]].append((D(row["step_s"]), D(row["voltage_v"]), -D(row["current_a"])))
    require(cases["samples"] == sum(map(len, traces.values())), "sample conservation")
    expected = {
        f"{model}_k{cell}_{rate}C_{temp:02d}degC.xlsx": (model, cell, temp, rate)
        for model, cell, temp, rate in product(source_spec["models"], source_spec["cells"],
                                               source_spec["ambient_c"], source_spec["label_rates_c"])
    }
    offsets = list(map(D, map(str, plan["voltage_offsets_V"])))
    floors = power_grid(plan)
    require(set(traces) == set(expected) == set(cases["cases"]), "complete physical cohort")
    require(cases["power_floors_W_per_kg"] == floors and cases["voltage_offsets_V"] == plan["voltage_offsets_V"]
            and cases["case_fields"] == ["duration_s", "energy_Wh_per_kg"], "complete result axes")
    tolerances = (D(str(plan["audit_time_tolerance_s"])), D(str(plan["audit_energy_tolerance_Wh_per_kg"])))
    maxima = [D(0), D(0)]
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(list))))
    for name, (model, cell, temp, _) in expected.items():
        mass = D(str(source_spec["models"][model]["listed_mass_kg"]))
        calculated = [stop_times(traces[name], mass, D(str(plan["cutoff_V"])), offset, floors)
                      for offset in offsets]
        require(len(cases["cases"][name]) == len(offsets), "all modeled voltage offsets")
        for table, observed in zip(calculated, cases["cases"][name]):
            require(len(observed) == len(floors), "all registered power floors")
            for floor, values in zip(floors, observed):
                for i, (actual, stored) in enumerate(zip(table[floor], values, strict=True)):
                    residual = abs(actual - D(str(stored)))
                    maxima[i] = max(maxima[i], residual)
                    require(residual <= tolerances[i], f"{name} at {floor}: residual {residual}")
        for floor in floors:
            energies = [table[floor][1] for table in calculated]
            require(energies == sorted(energies), "offset order of service energy")
            groups[temp][model][cell][floor].append(energies)
    intervals = check_summary(cases["summary"], groups, floors, D(str(plan["comparison_margin_Wh_per_kg"])),
                              tolerances[1])
    return {"status": "PASS", "result_sha256": digest(HERE / "results/study.json"),
            "recomputed_cases": len(traces) * len(offsets) * len(floors),
            "directed_interval_checks": intervals, "max_duration_error_s": float(maxima[0]),
            "max_energy_error_Wh_per_kg": float(maxima[1])}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -B audit.py <freeze-sha256>")
    print(json.dumps(audit(read(HERE / "protocol.json"), sys.argv[1]), sort_keys=True))
