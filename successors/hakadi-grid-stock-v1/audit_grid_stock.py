"""Verify the first power-admissible grid point and literal work integral."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product

from run_grid_stock import MICRO, NANO, bands, digest, require
from audit_band import Trace
from audit_power import check, from_prefix


def audit(plan, req, prior, model, base, series, samples, previous, archived, saved, marker):
    require(all(saved[k] == v for k, v in marker.items()) and saved["request_sha256"] == digest(bands.REQUEST)
            and saved["units"] == plan["units"], "same frozen request and units")
    low_ms, high_ms = req["persistence_interval_equivalent_ms"]
    domain = tuple(int(Q(value)/MICRO) for value in base["cutoff_domain_V"])
    shift = Q(model["maximum_initial_advance_mAh"], 1000)
    padding = Q(model["cutoff_offset_halfwidth_mV"], 1000)
    rating, eta = map(Q, (base["AC_discharge_W"], base["discharge_efficiency"]))
    require(saved["persistence_interval_equivalent_ms"] == [low_ms, high_ms], "same timer range")
    counts = Counter()
    rows = iter(saved["rows"])
    for rate, strings in sorted(req["counts_by_rate_C"].items()):
        raw = [samples[rate, 1], samples[rate, 2]]
        curves = [Trace(s) for s in raw]
        work = [t.prefix_work for t in curves]
        current = Q(min(i for trace in raw for _, _, i in trace), 10000)
        require(current == Q(series["rates"][rate]["reference_shared_current_A"]), "literal current")
        earliest = [trace.stop(domain[1]*MICRO+padding, Q(0)) for trace in curves]
        gaps = [trace.slice.voltages((0, shift))[0]-trace.slice.voltages((q, trace.slice.prefix(len(trace.samples)-1)[0]))[1]
                for trace, q in zip(curves, reversed(earliest), strict=True)]
        require(min(earliest) > shift and min(gaps) > 0
                and gaps == list(map(Q, previous["rates"][rate]["opening_derivative_margins_V"])), "literal worst initial advance")

        @cache
        def power(cut):
            stops = [t.stop(cut*MICRO-padding, high_ms*current/3600000) for t in curves]
            return stops, current*sum(t.lower(s) for t, s in zip(curves, stops, strict=True))

        @cache
        def terminal_work(cut):
            stops = [t.stop(cut*MICRO+padding, low_ms*current/3600000) for t in curves]
            return from_prefix(stops, Q(0), shift, work)

        evidence = archived["rates"][rate]
        for count, grid, radius in product(strings, req["programmed_cutoff_grids_mV"], req["extra_common_offset_halfwidths_uV"]):
            row = next(rows)
            require((rate, count, grid, radius) == tuple(row[k] for k in ("rate_C", "strings", "grid_mV", "extra_halfwidth_uV")),
                    "complete grid and offset roster")
            band = evidence["counts"][str(count)]["power"]
            cut = row["programmed_cutoff_uV"]
            choices = range(0, domain[1]+1, grid*1000)
            best, = [v for v in choices if v-radius >= band["pass_uV"] and v-grid*1000-radius <= band["fail_uV"]]
            fail = evidence["probes"]["power"][str(band["fail_uV"])]["resource"][1]
            require(cut == best and fail*NANO*eta*count < rating, "literal first power-admissible grid point")
            stops, lower = power(cut-radius)
            x, y = q = list(map(Q, row["power_witness_Ah"]))
            require(0 <= x <= stops[0] and 0 <= y <= stops[1] and abs(x-y) <= shift, "power witness lies in admissible strip")
            upper = current*sum(t.voltage(a)[1] for t, a in zip(curves, q, strict=True))
            lo, hi = row["terminal_power_nW"]
            require(rating <= lo*NANO*eta*count and lo*NANO <= lower <= upper <= hi*NANO, "literal power and AC rating")
            check(row["terminal_work_nWh"], terminal_work(cut+radius), NANO)
            counts["grid_rows_checked"] += 1
        power.cache_clear()
        terminal_work.cache_clear()
    require(next(rows, None) is None and counts["grid_rows_checked"] == 60, "every registered grid resource certified")
    return {"status": "PASS", "source_samples": sum(map(len, samples.values())), **counts}
