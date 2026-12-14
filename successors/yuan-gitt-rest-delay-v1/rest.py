"""Source-row admission and exact sampled rest-voltage comparisons."""

import csv
from decimal import Decimal, localcontext
from io import TextIOWrapper
from itertools import groupby

HEADER = ("Record number", "State", "Jump", "Cycle", "Steps", "Current(A)",
          "Voltage(V)", "Capacity(Ah)", "Energy(Wh)", "Relative Time(h:min:s.ms)", "Date(h:min:s.ms)")
DIRECTIONS = {"CC Chg": "charge", "CC DChg": "discharge"}


def need(criterion, explanation):
    if not criterion:
        raise ValueError(explanation)


def milliseconds(raw):
    h, m, sec = raw.split(":")
    s, ms = sec.split(".")
    need(all(field.isascii() and field.isdecimal() for field in (h, m, s, ms))
         and len(ms) == 3 and len(m) == len(s) == 2 and int(m) < 60 and int(s) < 60,
         "valid relative-time clock")
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def observations(rows, reference_s):
    need(len(rows) == reference_s + 1, "complete post-pulse rest grid")
    points = []
    for second, row in enumerate(rows):
        need(milliseconds(row[9]) == second * 1000 and Decimal(row[5]) == 0, "rest clock and zero current")
        v = Decimal(row[6])
        need(v.is_finite() and len(v.as_tuple().digits) <= 24, "finite exact source voltage")
        points.append((int(row[0]), v))
    return points


def analyze(points, plan):
    with localcontext() as ctx:
        ctx.prec = 40
        ref_record, reference = points[-1]
        departures = [(volts - reference) * 1000 for _, volts in points]
        magnitudes = list(map(abs, departures))
        worst = len(points) - 1
        landmarks = {}
        for second in reversed(range(len(points))):
            if magnitudes[second] >= magnitudes[worst]:
                worst = second
            if second in plan["landmarks_s"]:
                landmarks[str(second)] = {
                    "source_row": points[second][0], "signed_delta_mV": departures[second],
                    "worst_remaining_mV": magnitudes[worst], "worst_second": worst,
                    "worst_source_row": points[worst][0]
                }
        settling = {str(b): next((t + 1 for t in range(len(points) - 2, -1, -1) if magnitudes[t] > b), 0)
                    for b in plan["thresholds_mV"]}
        early = plan["early_flatness"]
        lo, hi = early["from_s"], early["to_s"]
        change = abs(departures[hi] - departures[lo])
        return {"reference_source_row": ref_record, "reference_V": reference, "landmarks": landmarks,
                "settling_s": settling, "early_change_mV": change,
                "false_flatness": change <= early["change_at_most_mV"] and magnitudes[hi] > early["later_deviation_above_mV"]}


def read_member(binary, plan):
    text = TextIOWrapper(binary, encoding="utf-8-sig", newline="")
    stream = csv.reader(text, strict=True)
    need(tuple(next(stream)) == HEADER, "published CSV fields")
    rows_seen = 0

    def ordered():
        nonlocal rows_seen
        for row in stream:
            rows_seen += 1
            need(len(row) == len(HEADER) and int(row[0]) == rows_seen, "complete record numbers")
            yield row

    preparation, pulse, rests = {}, None, []
    for step, (key, group) in enumerate(groupby(ordered(), lambda row: tuple(row[1:5])), start=1):
        state, _, cycle, step_number = key
        rows = list(group)
        need(step == int(step_number) and milliseconds(rows[0][9]) == 0, "contiguous observed steps at zero origin")
        if step <= 2:
            need(state == ("CCCV DChg", "Rest")[step - 1], "two initialization steps")
            preparation[state] = len(rows)
        elif state in DIRECTIONS:
            need(pulse is None, "each previous CC pulse has a rest")
            polarity = 1 if state == "CC Chg" else -1
            need(all(Decimal(row[5]) * polarity > 0 for row in rows), "CC pulse current sign")
            duration = milliseconds(rows[-1][9])
            need(0 < duration <= plan["nominal_pulse_duration_s"] * 1000, "positive pulse no longer than nominal")
            pulse = {"direction": DIRECTIONS[state], "pulse_step": step,
                     "pulse_rows": [int(rows[0][0]), int(rows[-1][0])], "pulse_duration_ms": duration}
        else:
            need(state == "Rest" and pulse is not None, "CC pulse paired with immediate rest")
            points = observations(rows, plan["reference_s"])
            rests.append({"rest_step": step, "cycle": int(cycle), **pulse, **analyze(points, plan)})
            pulse = None
    need(pulse is None and len(preparation) == 2, "full pulse/rest pairing")
    need(all(sum(r["direction"] == d for r in rests) == plan["expected_pulses_per_polarity_and_cell"]
             for d in DIRECTIONS.values()), "complete source pulse roster")
    return {"rows": rows_seen, "preparation_rows": preparation, "rests": rests}


def summarize(rests, plan):
    result = {}
    for second in map(str, plan["landmarks_s"]):
        entries = [r["landmarks"][second] for r in rests]
        result[second] = {
            "worst_absolute_sample_delta_mV": max(abs(e["signed_delta_mV"]) for e in entries),
            "worst_remaining_mV": max(e["worst_remaining_mV"] for e in entries),
            "sample_exceedances": {str(b): sum(abs(e["signed_delta_mV"]) > b for e in entries) for b in plan["thresholds_mV"]},
            "remaining_exceedances": {str(b): sum(e["worst_remaining_mV"] > b for e in entries) for b in plan["thresholds_mV"]}
        }
    return {"rests": len(rests), "short_pulses": sum(r["pulse_duration_ms"] < plan["nominal_pulse_duration_s"] * 1000 for r in rests),
            "false_flatness_count": sum(r["false_flatness"] for r in rests), "delays": result,
            "maximum_observed_settling_s": {str(b): max(r["settling_s"][str(b)] for r in rests) for b in plan["thresholds_mV"]}}
