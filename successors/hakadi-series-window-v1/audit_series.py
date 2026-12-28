"""Reintegrate series windows from native samples and verify the extrema."""

from fractions import Fraction as Q
from functools import cache

from audit import Slice
from study import points, require


def first_contacts(trace, levels):
    stops = {}
    j = 0
    for level in sorted(levels, reverse=True):
        while j < len(trace.samples) and trace.samples[j][1] > 10*level:
            j += 1
        require(0 < j < len(trace.samples), "literal first contact")
        v0, v1 = trace.samples[j-1][1], trace.samples[j][1]
        stops[level] = trace.partial(j-1, Q(v0-10*level, v0-v1))
    return stops


def check(saved, literal, tick):
    lo, hi = saved
    a, b = literal
    require(type(lo) is type(hi) is int and 0 <= hi-lo <= 2 and lo*tick <= a <= b <= hi*tick,
            "nWh enclosure contains the independent Simpson bracket")


def audit(plan, parent, roles, saved, marker):
    require(all(saved[k] == v for k, v in marker.items()) and saved["scope"] == plan["scope"], "same frozen study")
    all_samples = points(parent, roles)
    role_samples = {(r["label_rate_C"], r["cell"]): all_samples[r["name"]] for r in roles}
    a, b, step = plan["cutoffs_mV"]
    levels = range(a, b+1, step)
    d = plan["cutoff_offset_halfwidth_mV"]
    s = Q(plan["maximum_initial_advance_mAh"], 1000)
    tick = Q(plan["work_quantum_Wh"])
    require(tick == Q(1, 10**9) and set(saved["rates"]) == set(map(str, plan["rate_labels_C"])), "same rates and units")
    required = {c+e for c in levels for e in (-d, 0, d)}
    checked = 0
    for rate in plan["rate_labels_C"]:
        samples = [role_samples[rate, i] for i in (1, 2)]
        left, right = map(Slice, samples)
        p, q = (first_contacts(x, required) for x in (left, right))
        require(all(v[0] > s for x in (p, q) for v in x.values()), "both trajectories retain observed contact after any shift")
        bounds = [side.voltages((0, s))[0] - side.voltages((other[b+d][0], side.prefix(len(side.samples)-1)[0]))[1]
                  for side, other in ((left, q), (right, p))]
        pack = saved["rates"][str(rate)]
        current = Q(min(i for xs in samples for _, _, i in xs), 10000)
        require(min(bounds) > 0 and list(map(Q, pack["opening_minus_late_voltage_lower_V"])) == bounds
                and Q(pack["reference_shared_current_A"]) == current, "global voltage derivative sign and current floor")
        e, f = cache(left.at_charge), cache(right.at_charge)
        for c, row in zip(levels, pack["cases"], strict=True):
            l, lw = p[c]
            r, rw = q[c]
            stop = min(l, r)
            lo, hi = (f(stop) if l < r else e(stop)) if l != r else (lw, lw)
            nominal = (lo+lw, hi+lw) if l < r else (lo+rw, hi+rw)
            stranded = (rw-hi, rw-lo) if l < r else (lw-hi, lw-lo)
            require(row["cutoff_mV"] == c and Q(row["nominal_charge_Ah"]) == stop
                    and row["nominal_cutoff_cells"] == [j for j, k in enumerate((l, r), 1) if k == stop]
                    and Q(row["common_power_floor_W"]) == Q(2*(c-d), 1000)*current,
                    "literal charge stop, limiting cells and power floor")
            check(row["nominal_work_nWh"], nominal, tick)
            check(row["nominal_stranded_nWh"], stranded, tick)

            l, lw = p[c-d]
            r, rw = q[c-d]
            x, y = f(l) if l < r else e(r) if r < l else (lw, lw)
            constant = lw if l < r else rw
            check(row["maximum_work_nWh"], (x+constant, y+constant), tick)

            l, lw = p[c+d]
            r, rw = q[c+d]
            first = min(l-s, r)
            x, y = e(first+s) if first+s != l else (lw, lw)
            z, w = f(first) if first != r else (rw, rw)
            start_min, start_max = e(s)
            shifted_left = x+z-start_max, y+w-start_min
            first = min(l, r-s)
            x, y = e(first) if first != l else (lw, lw)
            z, w = f(first+s) if first+s != r else (rw, rw)
            start_min, start_max = f(s)
            shifted_right = x+z-start_max, y+w-start_min
            interval = tuple(map(min, zip(shifted_left, shifted_right, strict=True)))
            check(row["minimum_work_nWh"], interval, tick)

            candidates = [(Q(0), Q(0))]
            for other, cut, evaluate in ((q[c-d], l-s, f), (p[c-d], r-s, e)):
                reach, work = other
                if reach > cut:
                    u, v = evaluate(cut)
                    candidates.append((work-v, work-u))
            check(row["maximum_stranded_nWh"], tuple(map(max, zip(*candidates, strict=True))), tick)
            checked += 1
    return {"status": "PASS", "windows_audited": checked, "work_enclosures_checked": 5*checked,
            "raw_samples": sum(map(len, role_samples.values())), "global_derivative_checks": 2*len(saved["rates"])}
