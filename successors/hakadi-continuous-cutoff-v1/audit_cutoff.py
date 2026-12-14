"""Verify the voltage threshold certificates using independent Simpson quadrature."""

from fractions import Fraction as Q
from functools import cache

from audit import Slice
from audit_series import check
from run_series import require


def contact(trace, cutoff):
    p, q = (cutoff * 10000).as_integer_ratio()
    j = next((i for i, (_, v, _) in enumerate(trace.samples) if v*q <= p), None)
    require(j is not None and j > 0, "observed first contact with a preceding sample")
    v0, v1 = trace.samples[j-1][1], trace.samples[j][1]
    return trace.partial(j-1, Q(v0*q - p, (v0-v1)*q))


def literal_directions(traces, prefix, cutoff, advance):
    contacts = [contact(t, cutoff) for t in traces]
    for advance_pair in ((advance, 0), (0, advance)):
        taken = min(q - s for (q, _), s in zip(contacts, advance_pair))
        lo = hi = Q(0)
        for (q, e), s, at in zip(contacts, advance_pair, prefix):
            beginning = at(s)
            end = (e, e) if taken + s == q else at(taken + s)
            lo += end[0] - beginning[1]
            hi += end[1] - beginning[0]
        yield taken, (lo, hi)


def audit(plan, model, req, series, samples, saved):
    require(saved["study"] == plan["study"] and saved["request_sha256"] == plan["sizing_request_sha256"]
            and saved["scope"] == plan["scope"] and set(saved["rates"]) == set(series["rates"]), "same study and request")
    begin, end = map(Q, req["cutoff_domain_V"])
    demand = Q(req["AC_discharge_W"])
    efficiency = Q(req["discharge_efficiency"])
    d = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    s = Q(model["maximum_initial_advance_mAh"], 1000)
    tick = Q(1, 10**9)
    probes = work_checks = bisections = 0
    for rate, outcome in saved["rates"].items():
        pair = [samples[rate, cell] for cell in (1, 2)]
        left, right = map(Slice, pair)
        traces = (left, right)
        prefix = (cache(left.at_charge), cache(right.at_charge))
        qlate = [contact(t, end+d)[0] for t in reversed(traces)]
        gaps = [t.voltages((0,s))[0] - t.voltages((q,t.prefix(len(t.samples)-1)[0]))[1]
                for t,q in zip(traces, qlate)]
        current = Q(min(i for xs in pair for _, _, i in xs), 10000)
        require(min(qlate) > s and min(gaps) > 0 and list(map(Q, outcome["opening_derivative_margins_V"])) == gaps
                and Q(outcome["reference_shared_current_A"]) == current, "global derivative sign and current floor from native samples")
        for mv in plan["grid_controls_mV"][rate]:
            bands = [band for _, band in literal_directions(traces, prefix, Q(mv, 1000)+d, s)]
            band = outcome["grid_controls_nWh"][str(mv)]
            check(band, tuple(map(min, zip(*bands))), tick)
            require(band == next(row for row in series["rates"][rate]["cases"] if row["cutoff_mV"] == mv)["minimum_work_nWh"],
                    "original grid work bounds")
            work_checks += 1
        queries = (q for q in req["queries"] if q["rate"] == rate)
        for requested, returned in zip(queries, outcome["cases"], strict=True):
            require(requested == returned["query"], "same requested count and stock")
            stock, n = Q(requested["required_AC_Wh"]), requested["strings"]
            recorded = returned["probes"]
            require(recorded and Q(recorded[0]["retained_fraction"]) == 1, "rated probe always retained")
            a, b = Q(0), Q(1)
            feasible = None
            for idx, row in enumerate(recorded):
                probes += 1
                factor = Q(row["retained_fraction"])
                require(idx == 0 or factor == (a+b)/2, "replay every bisection role")
                multiplier = factor * n * efficiency
                maximum = (end - d) * 2 * current * multiplier
                state = row["status"]
                if maximum < demand:
                    require(state == "power_excluded" and Q(row["max_AC_W"]) == maximum, "power bound at domain endpoint")
                else:
                    c = Q(row["cutoff_V"])
                    delivered = (c-d)*2*current*multiplier
                    require(begin <= c <= end and delivered >= demand and (c == begin or delivered == demand),
                            "lowest voltage that satisfies power")
                    band = []
                    for direction, (q, bracket) in zip(row["directions"], literal_directions(traces, prefix, c+d, s), strict=True):
                        require(Q(direction["shared_charge_Ah"]) == q, "literal first-cell cutoff charge")
                        check(direction["work_nWh"], bracket, tick)
                        band.append(direction["work_nWh"])
                        work_checks += 1
                    require(row["minimum_work_nWh"] == list(map(min, zip(*band))), "lower work across mismatch directions")
                    lo, hi = [w * tick * multiplier for w in row["minimum_work_nWh"]]
                    require(list(map(Q, row["guaranteed_stock_band_AC_Wh"])) == [lo, hi], "same AC energy enclosure")
                    require(state == ("sufficient" if lo >= stock else "stock_excluded" if hi < stock else "unresolved"),
                            "correct enclosure classification")
                    if state == "sufficient":
                        feasible = c
                if idx:
                    if state == "sufficient":
                        b = factor
                    elif state != "unresolved":
                        a = factor
                    else:
                        require(idx == len(recorded)-1, "retain a terminal unresolved comparison")
            margin = returned["maximum_common_derating_fraction"]
            if requested["search_derating"] and recorded[0]["status"] == "sufficient":
                require(list(map(Q, margin)) == [1-b, 1-a] and Q(returned["derating_witness_cutoff_V"]) == feasible,
                        "certified derating bracket and feasible cutoff")
                require(len(recorded) == 1+plan["bisection_steps"] or recorded[-1]["status"] == "unresolved",
                        "all steps or a retained unresolved comparison")
                bisections += len(recorded)-1
            else:
                require(len(recorded) == 1 and margin is None and returned["derating_witness_cutoff_V"] is None,
                        "only registered bisections")
    return {"status": "PASS", "probes_checked": probes, "work_enclosures_checked": work_checks,
            "bisection_probes_checked": bisections, "raw_samples": sum(map(len, samples.values()))}
