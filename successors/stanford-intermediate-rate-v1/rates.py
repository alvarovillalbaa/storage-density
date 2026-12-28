"""Closed-form cutoff work and interpolation on measured trace metrics."""

from fractions import Fraction as Q
from itertools import pairwise


def cutoff_energy(trace, floor):
    first_t, first_v, *_ = trace[0]
    if first_v <= floor:
        return {"status": "at_start", "elapsed_s": Q(0), "work_Wh": Q(0)}
    work = Q(0)
    for (t0,v0,i0,_), (t1,v1,i1,_) in pairwise(trace):
        fraction = (v0-floor)/(v0-v1) if v1 <= floor else Q(1)
        dt = (t1-t0)*fraction
        v = v0 + fraction*(v1-v0)
        i = i0 + fraction*(i1-i0)
        work += dt * (2*v0*i0+v0*i+v*i0+2*v*i) / 21600
        if v1 <= floor:
            return {"status": "contact", "elapsed_s": t0+dt-first_t, "work_Wh": work}
    return {"status": "right_censored", "elapsed_s": trace[-1][0]-first_t, "work_Wh": work}


def metric_prediction(lower, upper, measured, voltage, power, rise):
    if lower is None or upper is None or measured is None:
        return {"status": "unavailable"}
    expected = [(x[0]+y[0])/2 for x,y in zip(lower, upper, strict=True)]
    observed = [x[0] for x in measured]
    slack = (expected[0]-voltage, expected[1]-power, rise-expected[2])
    qualifies = False if min(slack) < 0 else None if min(slack) == 0 else True
    return {"status": "complete", "predicted_test_pass": qualifies, "midpoint": expected,
            "measured": observed, "measured_minus_prediction": [a-b for a,b in zip(observed, expected, strict=True)]}


def contains(region, power, rise):
    if region is None:
        return False
    p, t = region
    return (power < p.value or power == p.value and p.closed) and (rise > t.value or rise == t.value and t.closed)
