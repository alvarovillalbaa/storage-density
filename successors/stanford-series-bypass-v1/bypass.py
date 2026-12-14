"""Exact voltage and work over fixed active-cell segments."""

from fractions import Fraction as Q
from typing import NamedTuple


class Stage(NamedTuple):
    cells: tuple
    profile: object


def stages(cells, endpoints, profile_type, enable_bypass):
    active = tuple(k for k, cutoff in endpoints.items() if not enable_bypass or cutoff != 0)
    start = Q(0)
    result = []
    while active:
        end = min(cells[k].profile.charge[-1] if endpoints[k] is None else endpoints[k] for k in active)
        if end > start:
            knots = sorted({start, end} | {q for k in active for q in cells[k].profile.charge if start < q < end})
            summed = [sum(cells[k].profile.at(q) for k in active) for q in knots]
            result.append(Stage(active, profile_type(tuple(knots), tuple(summed))))
        if any(endpoints[k] is None and cells[k].profile.charge[-1] == end for k in active):
            return result, "right_censored", end
        if not enable_bypass:
            return result, "first_cell", end
        active = tuple(k for k in active if endpoints[k] != end)
        start = end
    return result, "all_cells_removed", start


def service(cells, shape, floor, drop):
    stages, status, end = shape
    work = loss = Q(0)
    reached = []
    bus = None
    for stage in stages:
        ids, profile = stage
        start = profile.charge[0]
        loss_voltage = (len(cells) - len(ids)) * drop
        crossing, trip = profile.crossing(floor + loss_voltage)
        through = profile.charge[-1] if trip is None else trip
        added = sum(cells[k].work(through) - cells[k].work(start) for k in ids)
        dissipation = loss_voltage * (through - start)
        work += added
        loss += dissipation
        bus = profile.at(through) - loss_voltage
        reached.append({"active_cells": ids, "from_Ah": start, "through_Ah": through,
                        "raw_work_Wh": added, "drop_loss_Wh": dissipation})
        if trip is not None:
            status = "bus_at_stage_start" if crossing == "initial_at_or_below" else "bus_crossing"
            end = trip
            break
    return {"status": status, "through_Ah": end, "input_work_Wh": work, "drop_loss_Wh": loss,
            "net_work_Wh": work - loss, "final_stage_voltage_V": bus, "segments": reached}


def floor_for_gain(fixed, bypassed, cells, drop):
    baseline, status, first = fixed
    surviving = next((s for s in bypassed[0] if s.profile.charge[0] == first), None)
    if status != "first_cell" or surviving is None:
        return None
    post = surviving.profile.volts[0] - (cells - len(surviving.cells)) * drop
    return min(post, min(baseline[0].profile.volts)) if baseline else post
