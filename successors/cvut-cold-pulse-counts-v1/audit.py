"""Rebuild the scheduled completions and check all affine sign regions."""
from fractions import Fraction as Q
from itertools import pairwise, product
import sys

from study import admit, encode, first_capture, inputs, options


def expect(condition, code):
    if not condition:
        raise ValueError(code)


def events(source, pulses):
    now = source["initial_rest_s"]
    times = []
    for _ in range(pulses):
        now += source["configured_pulse_s"]
        times.append(now)
        now += source["between_pulses_rest_s"]
    return tuple(times)


def region_pairs(result, differences):
    sodium = result["sodium_strictly_ahead_below_cold_weight"]
    lead = result["lead_strict_weight_interval"]
    sodium = None if sodium is None else Q(sodium)
    weight = None if lead is None else Q(lead["lower_cold_weight"])
    expect(all(0 <= point <= 1 for point in (sodium, weight) if point is not None),
           "reported boundaries lie in the physical weight range")
    cold, mild = differences
    if sodium is not None:
        expect((1-sodium)*mild[0] + sodium*cold[0] == 0, "lower envelope root at sodium boundary")
    if lead is not None and not lead["includes_lower"]:
        expect((1-weight)*mild[1] + weight*cold[1] == 0, "upper envelope root at lead boundary")
    cuts = sorted({Q(0), Q(1)} | {x for x in (sodium, weight) if x is not None})
    for p in cuts + [(a+b)/2 for a, b in pairwise(cuts)]:
        more_sodium = sodium is not None and p < sodium
        more_lead = lead is not None and (p > weight or p == weight and lead["includes_lower"])
        yield p, more_sodium, more_lead


def verify(plan, source, saved):
    names, temperatures = plan["configuration"], plan["temperature_C"]
    counts = {(r["temperature_C"], r["configuration"]): r["count"] for r in source["rows"]}
    last = max(max(band) for band in counts.values())
    schedule = events(source, last)
    expect(tuple(saved["completion_s"]) == schedule, "event-by-event schedule reproduction")
    expect(Q(saved["commanded_Ah_per_full_pulse"])*3600 ==
           source["configured_current_A"]*source["configured_pulse_s"], "commanded load charge")
    elapsed_tests = [r["deadline_s"] for r in saved["deadline_landmarks"]]
    expect(elapsed_tests == plan["deadline_landmarks_s"], "same named deadline roster")
    for r in saved["deadline_landmarks"]:
        expect(sum(t <= r["deadline_s"] for t in schedule) == r["frontier_slots"], "deadline assignment")
    first = None
    signs = 0
    expect(len(saved["deadline_frontier"]) == last+1, "all completion regimes retained")
    for slots, row in enumerate(saved["deadline_frontier"]):
        expect(slots == row["slots"], "sorted deadline regimes")
        deadline = schedule[slots-1] if slots else 0
        plug = {}
        for temp, name in product(temperatures, names):
            bounds = [sum(t <= deadline for t in events(source, n)) for n in counts[temp, name]]
            plug[temp, name] = bounds
            expect(row["completed_pulses"][str(temp)][name] == bounds, "direct event count at the boundary")
        for name in names:
            expect(row["minimum_across_both_temperatures"][name] ==
                   list(map(min, zip(*(plug[t, name] for t in temperatures), strict=True))), "minimum over observed chamber cases")
        for name in names[:-1]:
            actual = row["relative_to_lead"][name]
            differences = []
            for temp in temperatures:
                outcomes = [left - right for left, right in product(plug[temp, name], plug[temp, names[-1]])]
                differences.append([min(outcomes), max(outcomes)])
            expect(actual["at_minus_15_C"] == differences[0] and actual["at_minus_5_C"] == differences[1],
                   "difference envelope by direct enumeration")
            for p, ahead_sodium, ahead_lead in region_pairs(actual, differences):
                values = [(1-p)*warm + p*cold for cold, warm in product(*differences)]
                expect(ahead_sodium == (min(values) > 0) and ahead_lead == (max(values) < 0),
                       "strict ordering at each endpoint and affine interior")
                signs += 1
            if name == "sodium_16V" and differences[1][0] > 0 and first is None:
                first = {"slots": slots, "deadline_s": deadline}
    expect(saved["earliest_mild_sodium_16V_gain"] == first, "earliest strict mild-condition advantage")
    return {"status": "PASS", "publication_cases": len(counts), "scheduled_completion_events": last,
            "deadline_regimes": last+1, "affine_sign_checks": signs,
            "named_deadlines": len(elapsed_tests)}


if __name__ == "__main__":
    args = options(False)
    plan, source, freeze = inputs()
    marker = admit(freeze, args.freeze_sha256)
    saved = first_capture(marker, args.study_sha256)
    expect(all(saved[k] == v for k, v in marker.items()), "original result identity")
    sys.stdout.buffer.write(encode(verify(plan, source, saved) | {"study_sha256": args.study_sha256}))
