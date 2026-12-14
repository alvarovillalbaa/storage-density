"""Read the HPPC pulse windows and build exact charge coordinates."""

import csv
from fractions import Fraction as Q
from itertools import groupby, pairwise

TICKS = 10000
CHARGE = 2 * 3600000 * TICKS
HEADER = ("step", "mode", "time", "voltage", "current")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def parse(payload):
    parser = csv.reader(payload.decode("ascii").splitlines(), strict=True)
    require(tuple(next(parser)) == HEADER, "known HPPC sample units")
    return [(int(s), int(m), int(t), int(v.replace(".", "")), int(i.replace(".", "")))
            for s, m, t, v, i in parser]


def mean_channels(rows):
    require(len(rows) >= 4, "populated pulse window")
    return tuple(Q(sum(row[index] for row in rows), len(rows)) for index in (3, 4))


def summarize(source, plan):
    marked = set(plan["discharge_pulse_steps"])
    mode, rest_mode = plan["pulse_mode"], plan["rest_mode"]
    runs = {}
    for (step, flag), block in groupby(enumerate(source), key=lambda item: item[1][:2]):
        if step in marked and flag == mode:
            require(step not in runs, "one contiguous pulse per registered instruction")
            runs[step] = list(block)
    require(list(runs) == plan["discharge_pulse_steps"], "complete ordered HPPC pulse roster")

    start = next(iter(runs.values()))[0][0]
    last = runs[plan["discharge_pulse_steps"][-1]][0][0]
    first_samples = {block[0][0]: step for step, block in runs.items()}
    coordinate = {}
    recorded = idle_zero = 0
    for j in range(start, last + 1):
        sample = source[j]
        if j > start:
            past = source[j - 1]
            dt = sample[2] - past[2]
            require(0 < dt <= plan["maximum_sample_gap_ms"], "bounded chronological HPPC clock")
            recorded -= dt * (sample[4] + past[4])
            idle_zero -= dt * sum(row[4] for row in (sample, past) if row[1] != rest_mode)
        if j in first_samples:
            coordinate[first_samples[j]] = {"recorded": Q(recorded, CHARGE), "idle_zero": Q(idle_zero, CHARGE)}

    out = []
    early_lo, early_hi = plan["early_sample_window_ms"]
    for step, indexed in runs.items():
        idx, first = indexed[0]
        stop = indexed[-1][1][2]
        start_ms = first[2]
        require(9000 <= stop - start_ms <= 10000, "observed nominal ten-second pulse")
        before = []
        while idx > 0 and start_ms - source[idx - 1][2] <= plan["pre_pulse_rest_ms"]:
            idx -= 1
            before.append(source[idx])
        early = [sample for _, sample in indexed if early_lo <= sample[2] - start_ms <= early_hi]
        end = [sample for _, sample in indexed if sample[2] > stop - plan["end_sample_window_ms"]]
        require(all(row[1] == rest_mode and row[2] < start_ms for row in before), "adjacent pre-pulse idle window")
        v0, i0 = mean_channels(before)
        ratios = {}
        for name, picks in (("early", early), ("end", end)):
            v, i = mean_channels(picks)
            require(i < 0 and i < i0 and v < v0, "finite positive discharge response ratio")
            ratios[name] = {"sample_count": len(picks), "mean_current_A": i / TICKS,
                            "mean_voltage_V": v / TICKS, "resistance_ohm": (v0 - v)/(i0 - i)}
        out.append({"step": step, "first_ms": start_ms, "last_ms": stop, "pulse_rows": len(indexed),
                    "charge_Ah": coordinate[step], "rest_rows": len(before), "rest_voltage_V": v0 / TICKS,
                    "rest_current_A": i0 / TICKS, "response": ratios})
    require(all(a["charge_Ah"][model] < b["charge_Ah"][model] for a, b in pairwise(out)
                for model in plan["pulse_charge_models"]), "strictly increasing charge anchors")
    return out


def static_profile(rows):
    total = 0
    charge = [0]
    for (a, _, i), (b, _, j) in pairwise(rows):
        total += (b - a) * (i + j)
        charge.append(total)
    return charge, [(v, i) for _, v, i in rows]
