"""Exact first-contact enclosures for sampled electrical and surface data."""

from fractions import Fraction as Q


def first_zero_or_negative(values):
    """Return (right sample, lower fraction, upper fraction) for a linear touch."""
    for j, y in enumerate(values):
        if y <= 0:
            x = Q(0) if j == 0 else values[j-1] / (values[j-1] - y)
            return j, x, x
    return None


def power_at(segment, fraction):
    _, a, b, c = segment
    return a + fraction * (b + fraction * c)


def work_to(segment, fraction):
    dt, a, b, c = segment
    return dt * fraction * (a + fraction * (b / 2 + fraction * c / 3)) / 3600


def electrical_curve(trace, mass, offset):
    voltages = [q[1] + offset for q in trace]
    currents = [q[2] for q in trace]
    powers = [v * i / mass for v, i in zip(voltages, currents, strict=True)]
    segments = []
    prefix = [Q(0)]
    for j in range(1, len(trace)):
        v0, v1 = voltages[j-1:j+1]
        i0, i1 = currents[j-1:j+1]
        dv, di = v1-v0, i1-i0
        dt = trace[j][0] - trace[j-1][0]
        segment = (dt, powers[j-1], (v0*di + i0*dv)/mass, dv*di/mass)
        segments.append(segment)
        prefix.append(prefix[-1] + work_to(segment, Q(1)))
    return voltages, powers, segments, prefix


def power_contact(curve, floor, steps):
    _, powers, segments, _ = curve
    for j, power in enumerate(powers):
        if power <= floor:
            if j == 0:
                return 0, Q(0), Q(0)
            if power == floor:
                return j, Q(1), Q(1)
            lo, hi = Q(0), Q(1)
            segment = segments[j-1]
            for _ in range(steps):
                mid = (lo + hi) / 2
                residual = power_at(segment, mid) - floor
                if residual == 0:
                    return j, mid, mid
                if residual > 0:
                    lo = mid
                else:
                    hi = mid
            return j, lo, hi
    return None


def surface_contacts(trace, budget, half_error):
    """The samplewise adverse, nominal and favorable rise contacts."""
    baseline = trace[0][3]
    return [
        first_zero_or_negative([Q(budget), *(budget - (row[3] - baseline + shift) for row in trace[1:])])
        for shift in (2*half_error, Q(0), -2*half_error)
    ]


def measure_contact(trace, curve, index, fraction):
    if index == 0:
        return Q(0), Q(0)
    segment = curve[2][index-1]
    duration = trace[index-1][0] - trace[0][0] + segment[0] * fraction
    return duration, curve[3][index-1] + work_to(segment, fraction)


def first_service(trace, curve, named_events):
    events = {name: (measure_contact(trace, curve, j, lo), measure_contact(trace, curve, j, hi))
              for name, event in named_events.items() if event is not None for j, lo, hi in (event,)}
    stop_time_hi = min(hi[0] for _, hi in events.values())
    causes = sorted(name for name, (lo, _) in events.items() if lo[0] <= stop_time_hi)
    return ([min(lo[0] for lo, _ in events.values()), stop_time_hi],
            [min(lo[1] for lo, _ in events.values()), min(hi[1] for _, hi in events.values())], causes)


def display(bounds, scale):
    lo, hi = [value * scale for value in bounds]
    return [lo.numerator // lo.denominator, -(-hi.numerator // hi.denominator)]


def loss_bounds(before_low, after_low, before_high, after_high):
    return [max(Q(0), before_low[0] - after_low[1]), max(Q(0), before_high[1] - after_high[0])]


def solve_trace(trace, mass, plan):
    offsets = list(map(Q, plan["voltage_offsets_V"]))
    curves = [electrical_curve(trace, mass, offset) for offset in offsets]
    voltage = [first_zero_or_negative([v-Q(plan["cutoff_V"]) for v in curve[0]]) for curve in curves]
    if any(event is None for event in voltage):
        raise ValueError("no observed voltage contact under a registered bias")
    floors = plan["power_floors_W_per_kg"]
    budget_tags = {str(budget): budget for budget in plan["surface_rise_budgets_K"]}
    error = Q(plan["independent_surface_reading_error_bound_K"])
    thermal = {tag: [None]*3 if budget is None else surface_contacts(trace, budget, error)
               for tag, budget in budget_tags.items()}
    scale = plan["display_units_per_second_or_Wh_per_kg"]
    roles, losses, powers = {}, {}, {}
    for floor in floors:
        power_events = [power_contact(curve, floor, plan["power_event_bisection_steps"]) for curve in curves]
        powers[str(floor)] = power_events

        def service(v_index, thermal_event):
            return first_service(trace, curves[v_index],
                                 {"voltage": voltage[v_index], "power": power_events[v_index], "rise": thermal_event})

        base = [service(i, None) for i in range(3)]
        roles[str(floor)] = {}
        losses[str(floor)] = {}
        for tag, events in thermal.items():
            rows = [service(i, event) for i, event in enumerate(events)]
            roles[str(floor)][tag] = [
                {"duration": display(t, scale), "work": display(e, scale), "first_limit_candidates": candidates}
                for t, e, candidates in rows
            ]
            if budget_tags[tag] is not None:
                after_low = service(0, events[2])[1]
                after_high = service(2, events[0])[1]
                losses[str(floor)][tag] = display(loss_bounds(base[0][1], after_low, base[2][1], after_high), scale)
    return {"voltage_events": voltage, "power_events": powers, "surface_events": thermal,
            "roles": roles, "thermal_loss": losses}
