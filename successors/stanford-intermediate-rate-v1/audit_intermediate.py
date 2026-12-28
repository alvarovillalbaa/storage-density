"""Check the new trace metrics, rate envelopes and cutoff work independently."""

import argparse
from fractions import Fraction as Q
from itertools import product
import json
import sys

from run_intermediate import HERE, PRIOR, bind, check_freeze, digest, encode, load_2c, need, previous, read

sys.path.insert(0, str(PRIOR))
from audit_frontier import endpoints, power_at_rise, sweep
sys.path.pop(0)


def work_reference(trace, floor):
    # The first sample seeds each interval's left value.
    start, v0, i0, _ = trace[0]
    if v0 <= floor:
        return {"status": "at_start", "elapsed_s": Q(0), "work_Wh": Q(0)}
    energy, before = Q(0), start
    for t,v,i,_ in trace[1:]:
        end = t if v > floor else before + (t-before)*(v0-floor)/(v0-v)
        length = end-before
        di, dv = (i-i0)*length/(t-before), (v-v0)*length/(t-before)
        energy += length * (v0*i0 + 4*(v0+dv/2)*(i0+di/2) + (v0+dv)*(i0+di)) / 21600
        if v <= floor:
            return {"status": "contact", "elapsed_s": end-start, "work_Wh": energy}
        before,v0,i0 = t,v,i
    return {"status": "right_censored", "elapsed_s": before-start, "work_Wh": energy}


def region_value(raw):
    return None if raw is None else tuple((Q(value),closed) for value,closed in raw)


def audit(plan, bound, stored, pin):
    upstream, old = bound
    traces, identities, spec, arms = previous.inputs(upstream)
    expanded, new_ids = load_2c(plan, spec)
    traces.update(expanded)
    identities.update(new_ids)
    door = {(model,temp,rate,k): name for name,(model,k,temp,rate) in identities.items()}
    floor = Q(upstream["cutoff_V"])
    power, rise = plan["primary"]["power_W_per_kg"], plan["primary"]["surface_rise_K"]
    shot = str(plan["primary"]["duration_s"])
    rates = [1, 2, 3]
    need(stored["study"] == plan["study"] and stored["freeze_sha256"] == pin
         and stored["sample_count_2C"] == sum(map(len, expanded.values()))
         and stored["trace_count_2C"] == len(expanded)
         and stored["rate_labels_C"] == rates and stored["new_rate_C"] == 2, "same frozen rate study")
    need(set(stored["traces_2C"]) == set(stored["midpoint_checks"]) == set(new_ids)
         and set(stored["energy_at_3V"])==set(identities), "complete matched ledger")

    stats = {"status": "PASS", "raw_prefix_checks": 0, "energy_work_checks": 0, "frontier_panels": 0,
             "matched_midpoint_arms": 0}
    works = {}
    for name, trace in traces.items():
        work = work_reference(trace, floor)
        need(json.loads(encode(work)) == stored["energy_at_3V"][name], "independent Simpson work and stop")
        works[name] = work
        stats["energy_work_checks"] += 1
    complete = {**old["traces"], **stored["traces_2C"]}
    for name, (model, _, _, _) in new_ids.items():
        mass = spec["models"][model]["listed_mass_kg"]
        for duration, (arm, (bias, error)) in product(plan["durations_s"], arms.items()):
            datum = endpoints(expanded[name], Q(duration), mass, bias, error, floor)
            need(json.loads(encode(datum)) == complete[name][str(duration)][arm], "exact 2C endpoint scan")
            stats["raw_prefix_checks"] += 1
    for t, model in product(spec["ambient_c"], spec["models"]):
        all_records = stored["cohorts"][str(t)][model]
        base_records = old["comparisons"][str(t)][model]
        for dur, arm in product(map(str,plan["durations_s"]), arms):
            cells = [{r: region_value(complete[door[model,t,r,k]][dur][arm]["region"]) for r in rates}
                     for k in spec["cells"]]
            report = all_records[dur][arm]
            result = report["extended"]
            intersections = {r:sweep([{r: c[r]} for c in cells],[r],True) for r in rates}
            need(json.loads(encode({r: found[0] if found else None for r,found in intersections.items()}))
                 == result["shared_by_rate"], "independent rate intersections")
            for shared, tag, key in ((True,"one_rate","one_common_rate_changed"),
                                     (False,"per_specimen","per_specimen_rate_changed")):
                fronts = sweep(cells,rates,shared)
                boundary = json.loads(encode(fronts))
                region = result[tag]
                need(region["corners"] == boundary and
                     report[key] == (boundary != base_records[dur][arm][tag]["corners"]),
                     "same independently swept extension")
                for p in upstream["power_floors_W_per_kg"]:
                    constraint = next((b for a,b in fronts if a >= (p,True)),None)
                    need(json.loads(encode(constraint)) == region["rise_floor_at_W_per_kg"][str(p)], "power inverse")
                for b in upstream["surface_rise_budgets_K"]:
                    stage = (b,False) if b is not None else None
                    options = [power_at_rise(cells,stage,r) for r in rates] if shared else [power_at_rise(cells,stage)]
                    ceiling = max((v for v in options if v is not None),default=None)
                    need(json.loads(encode(ceiling)) == region["power_ceiling_at_K"][str(b)], "surface inverse")
            stats["frontier_panels"] += 1
        for k in spec["cells"]:
            names = [door[model,t,r,k] for r in rates]
            a,b,c = (works[name] for name in names)
            work_diff = None if any(x["status"] == "right_censored" for x in (a,b,c)) else b["work_Wh"]-(a["work_Wh"]+c["work_Wh"])/2
            report = stored["midpoint_checks"][names[1]]
            need(json.loads(encode(work_diff))==report["observed_minus_midpoint_work_Wh"], "matched cutoff energy error")
            for arm in arms:
                q = [complete[name][shot][arm]["extrema"] for name in names]
                observed = region_value(complete[names[1]][shot][arm]["region"])
                eligible = observed is not None and observed[0] >= (power,True) and (rise,False) >= (
                    observed[1][0],not observed[1][1])
                expected = {"status":"unavailable","measured_test_pass":eligible}
                if None not in q:
                    lo,mid,hi = [[Q(x[0]) for x in row] for row in q]
                    sums = [a+b for a,b in zip(lo,hi,strict=True)]
                    margins = (sums[0]-2*floor,sums[1]-2*power,2*rise-sums[2])
                    predicted = False if any(v < 0 for v in margins) else True if all(v > 0 for v in margins) else None
                    expected |= {"status":"complete","predicted_test_pass":predicted, "measured":mid,
                                 "midpoint":[x/2 for x in sums], "measured_minus_prediction":[
                                     v - x/2 for v,x in zip(mid,sums,strict=True)]}
                need(json.loads(encode(expected)) == report["by_arm"][arm], "independent midpoint comparison")
                stats["matched_midpoint_arms"] += 1
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    p = HERE/"results/study.json"
    plan = read(HERE/"protocol.json")
    check_freeze(plan,args.freeze_sha256)
    record = audit(plan,bind(plan),read(p),args.freeze_sha256)
    print(encode(record | {"study_sha256":digest(p)}).decode(),end="")
