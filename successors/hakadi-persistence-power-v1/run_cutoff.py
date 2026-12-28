"""Recompute the traced power floor and certify continuous-cutoff sizing."""

import argparse
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
WORKSPACE = OWNER.parent
CONTINUOUS = HERE.with_name("hakadi-continuous-cutoff-v1")
PRIOR = HERE.with_name("hakadi-cutoff-persistence-v1")
RECEIPT = OWNER/"docs/results/2026/12-02/hakadi-cutoff-persistence-verification.json"
TOOL = OWNER/"tools/verify_hakadi_persistence_power_export.py"
OUT = HERE/"results"
FREEZE = HERE/"freeze.json"
sys.path[:0] = [str(CONTINUOUS),str(PRIOR)]
from run_cutoff import bind as bind_continuous, claim, curves_for, digest, enclosure, encoded, load, require
from persistence import terminal_work
from voltage import Curve, paired_voltage

NANO = Q(1,10**9)


def bind():
    plan = load(HERE/"protocol.json")
    receipt = load(RECEIPT)
    require(plan["parent_receipt_sha256"]==digest(RECEIPT)
            and receipt["status"]==receipt["independent_audit"]["status"]=="PASS","pinned persistence receipt")
    parents = {WORKSPACE/p:h for p,h in receipt["files_sha256"].items()}
    require(all(digest(p)==h for p,h in parents.items()),"same checked payload")
    result = PRIOR/"results/study.json"
    prior = load(result)
    require(digest(result)==receipt["study_sha256"] and prior["freeze_sha256"]==receipt["freeze_sha256"]
            and prior["study"]=="en02/hakadi-cutoff-persistence/1.0.0","known persistence outcomes")
    _, model, request, series, samples, previous_method = bind_continuous()
    require(load(CONTINUOUS/"freeze.json")==previous_method,"same archived support")
    parents.update({k:digest(k) for k in (RECEIPT,TOOL)})
    names = ("README.md","protocol.json","run_cutoff.py","voltage.py","audit_power.py")
    method = {"study":plan["study"],"binding_sha256":{str(p.relative_to(WORKSPACE)):h for p,h in parents.items()},
              "files_sha256":{p:digest(HERE/p) for p in names}}
    return plan,model,request,series,samples,prior,method


def required_factors(row,power,stock,multiplier):
    p0,p1 = row["terminal_power_nW"]
    e0,e1 = row["terminal_work_nWh"]
    scale = NANO*multiplier
    require(min(p0,e0)>0,"positive bounded resources")
    return (power/(scale*p1),power/(scale*p0)),(stock/(scale*e1),stock/(scale*e0))


def optimize(plan,query,req,probe):
    low,high = map(Q,req["cutoff_domain_V"])
    power = Q(req["AC_discharge_W"])
    stock = Q(query["required_AC_Wh"])
    multiplier = Q(req["discharge_efficiency"])*query["strings"]
    init = [low,high]
    visited = []
    upper = None
    best = None

    def at(c):
        nonlocal upper,best
        p,e = required_factors(probe(c),power,stock,multiplier)
        candidate = max(p[1],e[1])
        if upper is None or candidate<upper:
            upper,best=candidate,c
        return p,e

    at(low)
    at(high)
    for _ in range(plan["voltage_search_steps"]):
        mid = (low+high)/2
        p,e = at(mid)
        if p[0]>e[1]:
            low = mid
            side = "power"
        elif e[0]>p[1]:
            high = mid
            side = "work"
        else:
            visited.append([mid,"overlap"])
            break
        visited.append([mid,side])
    lower = max(at(high)[0][0],at(low)[1][0])
    require(lower<=upper,"ordered minimax resource certificate")
    return {"query":query,"initial_nominal_V":init,"cutoff_bracket_V":[low,high],
            "probes_and_binding_constraints":visited,"required_retained_fraction":[lower,upper],
            "witness_nominal_V":best,"common_derating_supremum_fraction":[1-upper,1-lower]}


def compute(context,marker):
    plan,model,req,series,samples,prior,_ = context
    shift = Q(model["maximum_initial_advance_mAh"],1000)
    radius = Q(model["cutoff_offset_halfwidth_mV"],1000)
    c_high = Q(req["cutoff_domain_V"][1])
    eta = Q(req["discharge_efficiency"])
    results = {}
    for rate, old in prior["rates"].items():
        traces,work,current = curves_for(samples,rate,model["charge_inversion_bits"])
        require(current==Q(series["rates"][rate]["reference_shared_current_A"]),"same reference current")
        curves = [Curve(t,w,plan["voltage_inversion_bits"]) for t,w in zip(traces,work)]
        earliest = [c.stop(c_high+radius,Q(0)) for c in curves]
        gaps = [c.local_voltage_range(0,shift)[0]-c.local_voltage_range(q,c.prefix_at(len(c.points)-1)[0])[1]
                for c,q in zip(traces,reversed(earliest))]
        require(min(earliest)>shift and min(gaps)>0,"global maximum-advance work certificate")
        c0 = Q(old["nominal_cutoff_V"])
        old_boundary = Q(old["fixed_work_conversion_factor"])
        outputs = []
        for ms in plan["persistence_equivalent_ms"]:
            increment = current*ms/3600000
            recorded = {}

            @cache
            def at(c):
                last = [trace.stop(c-radius,increment) for trace in curves]
                first = [trace.stop(c+radius,increment) for trace in curves]
                require(all(s>=t>shift for s,t in zip(last,first)),"supported chronological stop")
                voltage,witness = paired_voltage(curves,last,shift)
                power = enclosure(tuple(current*v for v in voltage),NANO)
                energy = enclosure(terminal_work(first,Q(0),shift,work),NANO)
                value = {"nominal_cutoff_V":c,"terminal_power_nW":power,"terminal_work_nWh":energy,
                         "power_stop_Ah":last,"work_stop_Ah":first,"power_witness_Ah":witness}
                recorded[c] = value
                return value

            baseline = at(c0)
            previous, = [row for row in old["selected_work_probes"] if row["equivalent_ms"]==ms]
            require(baseline["terminal_work_nWh"]==previous["at_cutoff"]["terminal_work_nWh"],
                    "same energy with new independent power calculation")
            fits = [optimize(plan,q,req,at) for q in req["queries"] if q["rate"]==rate]
            outputs.append({"equivalent_ms":ms,"fits":fits,
                            "inherited_cutoff_comparison":{"nominal_cutoff_V":c0,
                                "AC_power_W":[x*NANO*old_boundary for x in baseline["terminal_power_nW"]],
                                "AC_work_Wh":[x*NANO*old_boundary for x in baseline["terminal_work_nWh"]]},
                            "cutoff_probes":[recorded[c] for c in sorted(recorded)]})
        results[rate] = {"reference_shared_current_A":current,"opening_derivative_margins_V":gaps,
                         "conversion_efficiency":eta,"durations":outputs}
    return marker | {"request_sha256":digest(WORKSPACE/"energy-orchestration/successors/solar-hakadi-continuous-cutoff-v1/request.json"),
                     "units":plan["units"],"rates":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    context = bind()
    method = context[-1]
    if args.action=="seal":
        require(not OUT.exists(),"fresh persistence power study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned persistence power method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,result = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
    else:
        require(digest(result)==args.study_sha256 and load(first)==marker,"pinned first persistence power outcome")
    if args.action=="audit":
        from audit_power import audit
        proof = audit(context,marker,load(result))
        print(encoded(proof|{"study_sha256":args.study_sha256}).decode(),end="")
        return
    value = compute(context,marker)
    if args.action=="capture":
        claim(result,value)
    else:
        require(result.read_bytes()==encoded(value),"byte-identical persistence power replay")
    print(digest(result))


if __name__=="__main__":
    main()
