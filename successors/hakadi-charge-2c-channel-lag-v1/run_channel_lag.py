"""Certify a pinned recharge witness against intra-trace channel lag."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-jitter-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-jitter-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_2c_jitter as prior
from run_2c_jitter import I_SCALE, claim, digest, downward_traces, emit, need, read
from run_start_jitter import CurrentSignal, RollingVoltage, controls, literal_max_voltage, mean_interval, worst_gap
from run_charge_ceiling import Rolling
from audit_charge_ceiling import Quadrature


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["start_jitter_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified start-offset study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected, "confined verified input")
    _, _, inputs, _, method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same start-offset results")
    names = ("protocol.json", "README.md", "run_channel_lag.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, inputs, read(before), freeze


def inside(times, a, b):
    return times[bisect_right(times, a):bisect_left(times, b)]


def merged_knots(signal, a, b, offsets):
    return sorted({a, b, *inside(signal.times, a, b),
                   *(t-shift for shift in offsets for t in inside(signal.times, a+shift, b+shift))})


def direct_minimum(voltage, a, b):
    i, j = bisect_left(voltage.times, a), bisect_right(voltage.times, b)
    return min(voltage.at(a), voltage.at(b), *voltage.volts[i:j])


def voltage_envelope(voltage, current, a, b, lag, literal):
    """Return exact piece endpoints for the voltage lower envelope."""
    shifts = (-lag, lag)
    x = merged_knots(voltage, a, b, shifts)
    points = {}
    for left, right in pairwise(x):
        middle = Q(left+right, 2)
        i, j = bisect_left(voltage.times, middle-lag), bisect_right(voltage.times, middle+lag)
        lines = [(voltage.at(left+s), voltage.at(right+s)) for s in shifts]
        if i < j:
            low = min(voltage.volts[i:j])
            lines.append((low, low))
        fractions = {Q(0), Q(1)}
        for (z0, z1), (w0, w1) in combinations(lines, 2):
            dl, dr = z0-w0, z1-w1
            if dl*dr < 0:
                fractions.add(dl/(dl-dr))
        for f in fractions:
            t = left+f*(right-left)
            value = min(y0+f*(y1-y0) for y0, y1 in lines)
            need(t not in points or points[t] == value, "continuous voltage envelope")
            points[t] = value
    result = [(t, v, current.at(t)) for t,v in sorted(points.items())]
    need(all(v > 0 and i > 0 for _,v,i in result), "positive biased power factors")
    if literal:
        for (left, p, _), (right, q, _) in pairwise(result):
            mid = Q(left+right, 2)
            need(p == direct_minimum(voltage, left-lag, left+lag)
                 and q == direct_minimum(voltage, right-lag, right+lag)
                 and Q(p+q, 2) == direct_minimum(voltage, mid-lag, mid+lag),
                 "independent exact lower voltage envelope")
    return result


def power_certificate(trace, start, radius, lag, window, max_gap, literal):
    voltage = RollingVoltage(trace, literal)
    current = CurrentSignal(trace, literal)
    a, b = start-radius, start+radius
    need(voltage.times[0] <= a-lag <= b+window+lag <= voltage.times[-1], "complete expanded source support")
    envelope = voltage_envelope(voltage, current, a, b+window, lag, literal)
    integration = Quadrature if literal else Rolling
    power = integration(envelope, window, max_gap)
    knots = sorted({a,b,*inside(power.times,a,b),*(t-window for t in inside(power.times,a+window,b+window))})
    lower = min(min(controls(power,left,right,literal)) for left,right in pairwise(knots))
    samples = []
    for shift in sorted({-lag, 0, lag}):
        points = [(t, voltage.at(t+shift), current.at(t))
                  for t in merged_knots(voltage, a, b+window, (shift,))]
        actual = integration(points, window, max_gap)
        samples.extend((actual.mark(t)[0], shift, t) for t in (a, start, b))
    upper, shift, at = min(samples)
    need(lower <= upper, "power lower bound below attainable power")
    first, last = a-lag, b+window+lag
    peak = max(voltage.at(first), voltage.at(last), voltage.interior_peak(first,last))
    if literal:
        need(peak == literal_max_voltage(trace.points,first,last), "separate exact voltage maximum")
    return {"minimum_mean_power_enclosure_W": [lower,upper], "worst_sampled_power_lag_ms": shift,
            "worst_sampled_power_start_ms": at, "maximum_downshifted_voltage_ticks": peak,
            "voltage_support_ms": [first,last], "envelope_segments": len(envelope)-1}


def build(plan, inputs, before, marker, literal=False):
    window, quarter = before["charge_window_ms"], before["quarter_ms"]
    tick = Q(before["voltage_tick_V"])
    bias_v, bias_i = Q(before["voltage_bias_bound_V"]), Q(before["current_bias_bound_A"])
    floor = Q(before["base_pack_terminal_requirement_W"])+Q(before["reserve_W"])
    n = plan["count"]
    anchor = next(c for c in before["cases"] if Q(c["cap_ticks"]) == Q(plan["anchor_cap_ticks"]) and c["count"] == n)
    reference = next(c for c in before["cases"] if Q(c["cap_ticks"]) == Q(plan["upper_reference_cap_ticks"]) and c["count"] == n)
    low, high = anchor["attained_radius_ticks"], reference["excluded_radius_ticks"]
    need(high == low+1 and anchor["grid_maximum_closed"] and reference["grid_maximum_closed"],
         "inherited adjacent timing bounds")
    old = next(p for p in anchor["probes"] if p["radius_ticks"] == low)
    excluded = next(p for p in reference["probes"] if p["radius_ticks"] == high)
    need(old["status"] == "attained" and excluded["status"] == "excluded"
         and excluded["remaining_boxes"] == 0 and Q(anchor["required_pair_W"])*n == floor,
         "verified witness and a global zero-lag exclusion")
    radius = Q(old["radius_ms"])
    starts = [Q(w["nominal_start_ms"]) for w in old["witness"]]
    archive = downward_traces(inputs, bias_v/tick, bias_i*I_SCALE, literal)
    traces = [archive[row["trace_index"]] for row in before["archive"]]
    need(sum(len(trace.points) for trace in traces) == before["post_2c_samples"]
         and [trace.cell for trace in traces] == [1,2]
         and [w["trace_index"] for w in old["witness"]] == [0,1]
         and 2*bias_v == tick and window == 4*quarter, "same post-2C trace and bias model")
    intervals = []
    for trace,start in zip(traces,starts,strict=True):
        signal = CurrentSignal(trace,literal)
        intervals.append([mean_interval(trace.model,signal,start-radius+j*quarter,start+radius+j*quarter,quarter,literal)
                          for j in range(4)])
    mismatch = max(worst_gap(x,y) for x,y in zip(*intervals,strict=True))
    need(mismatch == Q(old["nominal_worst_quarter_gap_A"]) and
         mismatch+2*bias_i <= Q(before["tolerance_A"]), "same exact worst current difference")
    lags = plan["lag_radii_ms"]
    need(lags and lags[0] == 0 and lags == sorted(set(lags)), "sorted lag sensitivity grid with zero control")
    _,phase,_,_,_ = inputs
    max_gap = phase["maximum_observed_gap_ms"]
    cases = []
    cap_high = Q(reference["cap_ticks"])*tick
    for lag in lags:
        windows = [power_certificate(t,s,radius,lag,window,max_gap,literal) for t,s in zip(traces,starts,strict=True)]
        lower,upper = [n*sum(x) for x in zip(*(w["minimum_mean_power_enclosure_W"] for w in windows),strict=True)]
        peak = max((w["maximum_downshifted_voltage_ticks"]+1)*tick for w in windows)
        if lag == 0:
            need(lower == n*Q(old["pair_worst_mean_power_enclosure_W"][0])
                 and max(w["maximum_downshifted_voltage_ticks"] for w in windows) ==
                 max(Q(w["downshifted_peak_voltage_ticks"]) for w in old["witness"]), "same zero-lag certificate")
        status = "unresolved"
        if lower >= floor and peak <= cap_high:
            status = "attained"
        elif upper < floor or peak > cap_high:
            status = "excluded_witness"
        cases.append({"voltage_to_current_lag_radius_ms": lag, "witness_status_at_upper_cap": status,
                      "worst_pack_mean_power_enclosure_W": [lower,upper],
                      "pack_terminal_reserve_lower_W": lower-Q(before["base_pack_terminal_requirement_W"]),
                      "witness_worst_peak_voltage_V": peak,
                      "closed_cap_interval_V": [peak,cap_high] if status == "attained" else None,
                      "windows": windows})
        print(f"Checked lag radius {lag} ms: {status}",file=sys.stderr,flush=True)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V",
              "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W", "preceding_discharge_label_C",
              "post_2c_samples")
    return marker | {k: before[k] for k in fields} | {"count": n, "archive": before["archive"],
                     "nominal_start_ms": starts, "attained_start_radius_ms": radius,
                     "excluded_start_radius_ms_at_upper_cap": excluded["radius_ms"],
                     "worst_quarter_gap_A": mismatch+2*bias_i, "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh intra-trace lag study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned lag method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned lag result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same lag bounds and certificates")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "lag_radii_checked": len(result["cases"]),
                                      "attained_lag_radii": sum(c["witness_status_at_upper_cap"] == "attained" for c in result["cases"]),
                                      "post_2c_samples": result["post_2c_samples"]}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
