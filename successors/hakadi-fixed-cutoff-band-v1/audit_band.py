"""Check cutoff boundaries against separate literal trace integration."""

from collections import Counter
from fractions import Fraction as Q
import runpy

from run_band import MICRO, NANO, PARENT, REQUEST, digest, require
from audit_power import AH, LiteralTrace, check, from_prefix


class Trace(LiteralTrace):
    voltage = runpy.run_path(str(PARENT / "audit-v1.0.1/audit_v101.py"),
                             init_globals={"AH": AH, "require": require})["voltage"]


def boundary(kind, result, values, domain, threshold):
    fail, good = (result[k] for k in ("fail_uV", "pass_uV"))
    a, b = sorted((fail, good))
    require(domain[0] <= a < b <= domain[1] and (fail < good) == (kind == "power"),
            "ordered strict exclusion and attaining admission endpoints")
    require(values[str(fail)]["resource"][1] < threshold <= values[str(good)]["resource"][0],
            "literal upper estimate fails and lower estimate passes")
    neutral = result["indeterminate_uV"]
    if b-a == 1:
        require(neutral is None, "adjacent microvolts close the boundary")
    else:
        require(neutral == (a+b)//2, "unresolved bracket records its midpoint")
        lo, hi = values[str(neutral)]["resource"]
        require(lo < threshold <= hi, "midpoint is genuinely unclassified")


def audit(plan, req, prior, model, base, series, samples, old, saved, marker):
    require(all(saved[k] == v for k, v in marker.items()) and saved["request_sha256"] == digest(REQUEST)
            and saved["units"] == plan["units"], "same frozen request and unit boundary")
    domain = tuple(int(Q(value)/MICRO) for value in base["cutoff_domain_V"])
    low_ms, high_ms = req["persistence_interval_equivalent_ms"]
    shift = Q(model["maximum_initial_advance_mAh"], 1000)
    padding = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    eta = Q(base["discharge_efficiency"])
    counts = Counter()
    require(saved["rates"].keys() == req["counts_by_rate_C"].keys(), "complete rate roster")
    for rate, row in saved["rates"].items():
        raw = [samples[rate, 1], samples[rate, 2]]
        curves = [Trace(s) for s in raw]
        work = [t.prefix_work for t in curves]
        current = Q(min(i for trace in raw for _, _, i in trace), 10000)
        require(current == Q(series["rates"][rate]["reference_shared_current_A"]) == Q(row["reference_current_A"]),
                "literal reference current and declared conversion scale")
        earliest = [trace.stop(domain[1]*MICRO+padding, Q(0)) for trace in curves]
        gaps = [trace.slice.voltages((0, shift))[0]-trace.slice.voltages((q, trace.slice.prefix(len(trace.samples)-1)[0]))[1]
                for trace, q in zip(curves, reversed(earliest), strict=True)]
        require(min(earliest) > shift and min(gaps) > 0
                and gaps == list(map(Q, old["rates"][rate]["opening_derivative_margins_V"])), "literal worst initial advance")
        require(row["probes"].keys() == {"power", "work"}, "both resources certified")
        for kind, values in row["probes"].items():
            for value, probe in values.items():
                cut = int(value)
                require(str(cut) == value and domain[0] <= cut <= domain[1], "original microvolt grid")
                if kind == "power":
                    stops = [trace.stop(cut*MICRO-padding, high_ms*current/3600000) for trace in curves]
                    x, y = q = list(map(Q, probe["witness_Ah"]))
                    require(0 <= x <= stops[0] and 0 <= y <= stops[1] and abs(x-y) <= shift, "power witness lies in admissible strip")
                    lower = current*sum(trace.lower(end) for trace, end in zip(curves, stops, strict=True))
                    upper = current*sum(trace.voltage(at)[1] for trace, at in zip(curves, q, strict=True))
                    lo, hi = probe["resource"]
                    require(0 < lo <= hi and lo*NANO <= lower <= upper <= hi*NANO, "literal voltage power enclosures")
                else:
                    stops = [trace.stop(cut*MICRO+padding, low_ms*current/3600000) for trace in curves]
                    check(probe["resource"], from_prefix(stops, Q(0), shift, work), NANO)
                require(stops == list(map(Q, probe["stop_Ah"])), "literal endpoint of sustained contact")
                counts[f"{kind}_probes_checked"] += 1
        stock, = [Q(row["required_AC_Wh"]) for row in base["queries"] if row["rate"] == rate and row["stock_role"] == "witnessed"]
        require(row["counts"].keys() == set(map(str, req["counts_by_rate_C"][rate])), "complete count roster")
        for n, result in row["counts"].items():
            factor = int(n)*NANO*eta
            for name, needed in (("power", Q(base["AC_discharge_W"])), ("work", stock)):
                boundary(name, result[name], row["probes"][name], domain, needed/factor)
                counts["cutoff_boundaries_checked"] += 1
                counts["unresolved_microvolt_boundaries"] += result[name]["indeterminate_uV"] is not None
    return {"status": "PASS", "source_samples": sum(map(len, samples.values())), **counts}
