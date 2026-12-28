"""Series composition and two cutoff rules on common observed charge."""

from bisect import bisect_right
from fractions import Fraction as Q


def compare(cells, summed, cutoff):
    """Compare endpoints from Chord objects and their common-support voltage sum."""
    support = summed.charge[-1]
    individual = {}
    for name, curve in cells.items():
        state, charge = curve.crossing(cutoff)
        individual[name] = {"state": state, "stop_Ah": charge,
                            "stop_Wh": None if charge is None else curve.work(charge)}

    reached = [row["stop_Ah"] for row in individual.values()
               if row["stop_Ah"] is not None and row["stop_Ah"] <= support]
    first_charge = min(reached) if reached else None
    limiters = [name for name, row in individual.items()
                if first_charge is not None and row["stop_Ah"] == first_charge]
    first_state = ("right_censored" if first_charge is None else
                   "initial_at_or_below" if first_charge == 0 else "crossed")
    total_state, total_charge = summed.crossing(len(cells) * cutoff)

    def endpoint(state, stop):
        observed = support if stop is None else stop
        return {"state": state, "stop_Ah": stop, "through_Ah": observed,
                "through_Wh": sum(curve.work(observed) for curve in cells.values())}

    first = endpoint(first_state, first_charge)
    total = endpoint(total_state, total_charge)
    low = {}
    through = total["through_Ah"]
    for name, curve in cells.items():
        profile = curve.profile
        end = bisect_right(profile.charge, through)
        low[name] = min(min(profile.volts[:end]), profile.at(through))

    standalone = [row["stop_Wh"] for row in individual.values()]
    standalone_work = None if None in standalone else sum(standalone)
    stranded = None if standalone_work is None or first_charge is None else (
        standalone_work - first["through_Wh"])
    delay = None if first_charge is None else through - first_charge
    extra = None if delay is None else total["through_Wh"] - first["through_Wh"]
    if any(x is not None and x < 0 for x in (stranded, delay, extra)):
        raise ValueError("positive voltages and ordered cutoff endpoints")
    if total_charge is not None and first_charge is None:
        raise ValueError("total threshold implies an individual cutoff on common support")
    return {
        "cutoff_V": cutoff,
        "common_support_Ah": support,
        "individual_endpoints": individual,
        "first_cell": {**first, "limiting_cells": limiters,
                       "mean_voltage_at_stop_V": None if first_charge is None else
                       summed.at(first_charge) / len(cells)},
        "total_voltage": {**total, "lowest_individual_V": low,
                          "lowest_cell_V": min(low.values()),
                          "strictly_below_cells": [name for name, v in low.items() if v < cutoff]},
        "standalone_sum_Wh": standalone_work,
        "stranded_Wh": stranded,
        "stranded_fraction": stranded / standalone_work if stranded is not None and standalone_work else None,
        "delay_coverage": ("unavailable" if delay is None else
                           "observed_lower_bound" if total_charge is None else "exact"),
        "observed_delay_Ah": delay,
        "observed_extra_Wh": extra,
        "positive_delay_with_below_threshold": delay is not None and delay > Q(0) and min(low.values()) < cutoff,
    }
