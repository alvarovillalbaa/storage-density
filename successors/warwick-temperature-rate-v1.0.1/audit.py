"""Independently integrate cycler power and check all transfer contrasts."""

from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext
from itertools import pairwise, product
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
EPS = D("1e-50")


def decimal(value):
    numerator, _, denominator = str(value).partition("/")
    return D(numerator) / D(denominator or 1)


def close(value, exact):
    assert abs(decimal(value) - exact) <= EPS, (value, str(exact))


def simpson(a, b, portion):
    t, v, i = a
    end_t, end_v, end_i = b
    h = (end_t - t) * portion / 3600
    midpoint_i = i + (end_i - i) * portion / 2
    midpoint_v = v + (end_v - v) * portion / 2
    finished_i, finished_v = 2 * midpoint_i - i, 2 * midpoint_v - v
    return h * midpoint_i, h * (v * i + 4 * midpoint_v * midpoint_i + finished_v * finished_i) / 6


def through(rows, cutoff):
    q = e = D(0)
    if rows[0][1] <= cutoff:
        return q, e
    for a, b in pairwise(rows):
        if b[1] <= cutoff:
            part = (cutoff - a[1]) / (b[1] - a[1])
            dq, de = simpson(a, b, part)
            return q + dq, e + de
        dq, de = simpson(a, b, D(1))
        q += dq
        e += de
    return None


def sample(archive, manifest, thresholds):
    discharges = {}
    rows = ties = changes = 0
    with ZipFile(archive) as z:
        for entry in manifest["members"]:
            cycles = defaultdict(list)
            with io.TextIOWrapper(z.open(entry["member"]), encoding="latin1", newline="") as file:
                raw = csv.reader(file)
                for log in raw:
                    if len(log) < 9 or (log[0], log[1]) != ("11", "DCH"):
                        continue
                    cycles[int(log[4])].append((D(log[2]), D(log[7]), -D(log[8])))
            for cycle, values in cycles.items():
                key = entry["cell"], entry["temperature_C"], cycle
                assert key not in discharges
                discharges[key] = {v: through(values, v) for v in thresholds}
                rows += len(values)
                for first, second in pairwise(values):
                    if first[0] == second[0]:
                        assert abs(first[1] - second[1]) <= D("0.001") and abs(first[2] - second[2]) <= D("0.001")
                        ties += 1
                        changes += first[1] != second[1]
    return discharges, rows, ties, changes


def check_pair(record, keys, data, cutoff, offset):
    scored, vertices = 0, 0
    for cycle in (1, 2):
        result = record["cycles"][str(cycle)]
        roster = [(*k, cycle) for k in keys]
        if not all(k in data for k in roster):
            assert result["status"] == "cycle_absent"
            continue
        stats = [data[k][cutoff] for k in roster]
        if None in stats:
            assert result["status"] == "censored"
            continue
        (q0, e0), (q1, e1), (q2, e2), (q3, e3) = stats
        if e0 == 0:
            assert result["status"] == "zero_reference"
            continue
        predicted = e1 / e0 * e2
        close(result["predicted_Wh"], predicted)
        close(result["actual_Wh"], e3)
        close(result["error_Wh"], predicted - e3)
        if all(q > 0 for q, _ in stats):
            qhat = q1 / q0 * q2
            pred_mean, actual_mean = predicted / qhat, e3 / q3
            reach = ((qhat * actual_mean - e3) + (predicted - q3 * pred_mean)) / 2
            close(result["reach_Wh"], reach)
            close(result["voltage_Wh"], predicted - e3 - reach)
            assert result["reach_dominates"] == (abs(reach) > abs(predicted - e3 - reach))
        scored += 1
    for name, cycles in (("cycle_one_offset_error_Wh", (1,)), ("either_cycle_and_offset_error_Wh", (1, 2))):
        values = [[data[(*k, c)][cutoff + d] for c, d in product(cycles, (-offset, offset)) if (*k, c) in data]
                  for k in keys]
        band = record[name]
        if any(None in role for role in values) or any(e == 0 for _, e in values[0]):
            assert band is None
            continue
        evaluated = [b[1] / a[1] * c[1] - d[1] for a, b, c, d in product(*values)]
        close(band[0], min(evaluated))
        close(band[1], max(evaluated))
        vertices += len(evaluated)
    return scored, vertices


def main(path):
    plan, manifest, report = [json.loads((HERE / f).read_bytes()) for f in (
        "protocol.json", "source-manifest.json", "results/study.json")]
    offset = D(plan["offset_V"])
    levels = {D(v) + n * offset for v, n in product(plan["cutoffs_V"], (-1, 0, 1))}
    source, rows, ties, changes = sample(path, manifest, levels)
    assert len(source) == report["discharges"] == 47 and rows == report["discharge_samples"]
    assert report["clock_ties"] == {"count": ties, "voltage_changes": changes, "elapsed_seconds": 0}
    endpoint_count = len(source) * len(levels)
    scored = vertices = pairing_count = 0
    for cold, cases in report["by_cold_C"].items():
        for cutoff, section in cases.items():
            assert {(p["donor"], p["target"]) for p in section["rows"]} == set(product(range(789, 793), range(793, 797)))
            for p in section["rows"]:
                donor, target, cold_deg = p["donor"], p["target"], int(cold)
                roles = ((donor, 25), (donor, cold_deg), (target, 25), (target, cold_deg))
                a, b = check_pair(p, roles, source, D(cutoff), offset)
                scored += a
                vertices += b
                pairing_count += 1
    print(json.dumps({"status": "PASS", "discharges": len(source), "loaded_samples": rows,
                      "integrated_endpoints": endpoint_count, "pairing_roles": pairing_count,
                      "checked_cycle_scores": scored, "offset_and_repeat_vertices": vertices,
                      "clock_ties": ties, "clock_ties_with_voltage_changes": changes}))


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec=65
        main(Path(sys.argv[1]))
