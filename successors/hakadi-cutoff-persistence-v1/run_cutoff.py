"""Replay the zero-dwell cliffs and measure their sensitivity to persistence."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

from persistence import anchors, episodes, records, terminal_work, width

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
WORKSPACE = OWNER.parent
CONTINUOUS = HERE.with_name("hakadi-continuous-cutoff-v1")
LIMITS = HERE.with_name("hakadi-cutoff-limits-v1")
RECEIPT = OWNER/"docs/results/2026/12-02/hakadi-cutoff-limits-verification.json"
TOOL = OWNER/"tools/verify_hakadi_persistence_export.py"
OUT = HERE/"results"
FREEZE = HERE/"freeze.json"
sys.path.insert(0,str(CONTINUOUS))
from run_cutoff import SCALE, bind as bind_continuous, claim, curves_for, digest, enclosure, encoded, load, require


def bind():
    plan = load(HERE/"protocol.json")
    receipt = load(RECEIPT)
    require(plan["one_sided_receipt_sha256"]==digest(RECEIPT) and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
            "pinned one-sided verification")
    parents = {WORKSPACE/p:h for p,h in receipt["files_sha256"].items()}
    require(all(digest(p)==h for p,h in parents.items()),"same checked payload")
    result = LIMITS/"results/study.json"
    prior = load(result)
    require(digest(result)==receipt["study_sha256"] and prior["freeze_sha256"]==receipt["freeze_sha256"]
            and prior["study"]=="en02/hakadi-cutoff-limits/1.0.0","known one-sided results")
    _, model, request, series, samples, previous_method = bind_continuous()
    require(load(CONTINUOUS/"freeze.json")==previous_method,"same archived support")
    parents.update({k:digest(k) for k in (RECEIPT,TOOL)})
    names = ("README.md","protocol.json","run_cutoff.py","persistence.py","audit_persistence.py")
    method = {"study":plan["study"],"binding_sha256":{str(p.relative_to(WORKSPACE)):h for p,h in parents.items()},
              "files_sha256":{p:digest(HERE/p) for p in names}}
    return plan,model,request,series,samples,prior,method


def branch(closed, strict, charge_per_second, t):
    q = t*charge_per_second
    return {"at_cutoff_start_Ah": anchors(closed,q,True), "left_voltage_start_Ah": anchors(strict,q,False)}


def branch_points(histories, scale, cap):
    return sorted({Q(0), cap} | {width(row)/scale for h in histories for row in h if width(row)<=cap*scale})


def minimum_dwell(plan, closed, points, scale, work, shift, target_work, tick):
    """Find a jump certificate first, then bracket any continuous crossing."""
    def band(at, chosen):
        return terminal_work(chosen,at*scale,shift,work)

    def rated(at):
        return band(at,anchors(closed,at*scale,True))

    upper = points[-1]
    original = rated(Q(0))
    top = rated(upper)
    require(original[1] < target_work, "zero dwell misses the inherited stock target")
    if top[1] < target_work:
        return {"status":"excluded_through_maximum","maximum_equivalent_s":upper,
                "maximum_work_nWh":enclosure(top,tick)}
    for boundary in points[:-1]:
        exact = rated(boundary)
        after = band(boundary,anchors(closed,boundary*scale,False))
        if exact[1] < target_work <= after[0]:
            return {"status":"unattained_jump_infimum","infimum_equivalent_s":boundary,
                    "work_at_infimum_nWh":enclosure(exact,tick),"work_right_limit_nWh":enclosure(after,tick)}
    low = Q(0)
    high = upper
    if top[0] < target_work:
        return {"status":"unresolved_at_maximum","maximum_equivalent_s":upper,
                "maximum_work_nWh":enclosure(top,tick)}
    for _ in range(plan["stock_bisection_steps"]):
        t = (low+high)/2
        wlo, whi = rated(t)
        if wlo >= target_work:
            high=t
        elif whi < target_work:
            low=t
        else:
            break
    return {"status":"bracketed","infimum_bracket_equivalent_s":[low,high],
            "work_at_lower_nWh":enclosure(rated(low),tick),"work_at_upper_nWh":enclosure(rated(high),tick)}


def compute(context, marker):
    plan,model,req,series,samples,prior,_ = context
    cap = Q(plan["maximum_persistence_equivalent_s"])
    radius = Q(model["cutoff_offset_halfwidth_mV"],1000)
    shift = Q(model["maximum_initial_advance_mAh"],1000)
    tick = Q(model["work_quantum_Wh"])
    results = {}
    for rate, old in prior["rates"].items():
        require(old["status"]=="unattained_supremum","previous cliff certified")
        query, = [r for r in req["queries"] if r["rate"]==rate and r["stock_role"]=="witnessed"]
        factor = (1-Q(old["maximum_common_derating_supremum"]))*Q(req["discharge_efficiency"])*query["strings"]
        level = Q(old["candidate_effective_cutoff_V"])
        require(level==Q(old["nominal_cutoff_V"])+radius,"inherited upper threshold")
        curves,work,current = curves_for(samples,rate,model["charge_inversion_bits"])
        require(current==Q(series["rates"][rate]["reference_shared_current_A"]),"same reference series clock")
        scale = current/3600
        history = [[list(records(episodes(c,level,strict,SCALE),scale*cap)) for c in curves] for strict in (False,True)]
        closed, strict = history
        require(all(width(h[-1])>scale*cap and h[0]["start_Ah"]>shift for arm in history for h in arm),
                "every trigger follows all openings and stays on observed support")
        earliest = [h[0]["start_Ah"] for h in closed]
        gaps = [c.local_voltage_range(0,shift)[0]-c.local_voltage_range(q,c.prefix_at(len(c.points)-1)[0])[1]
                for c,q in zip(curves,reversed(earliest))]
        require(min(gaps)>0,"all continuous advances bounded by the maximum advance corners")
        points = branch_points(closed+strict,scale,cap)
        regions = []
        for i,t in enumerate(points):
            regions.append({"kind":"point","range_equivalent_s":[t,t],**branch(closed,strict,scale,t)})
            if i+1<len(points):
                u = points[i+1]
                regions.append({"kind":"open_interval","range_equivalent_s":[t,u],**branch(closed,strict,scale,(t+u)/2)})
        comparison = []
        for ms in plan["report_equivalent_ms"]:
            t = Q(ms,1000)
            require(0<=t<=cap,"probe within persistence domain")
            anchor = branch(closed,strict,scale,t)
            row = {"equivalent_ms":ms}
            for name,key in (("at_cutoff","at_cutoff_start_Ah"),("left_voltage_limit","left_voltage_start_Ah")):
                w = terminal_work(anchor[key],t*scale,shift,work)
                nwh = enclosure(w,tick)
                row[name] = {"cell_stop_Ah":[a+t*scale for a in anchor[key]],"terminal_work_nWh":nwh,
                             "converted_work_band_Wh":[x*tick*factor for x in nwh]}
            comparison.append(row)
        zero = comparison[0]
        for name, precursor in (("at_cutoff","equal"),("left_voltage_limit","left_limit")):
            controlled = zero[name]
            require(controlled["cell_stop_Ah"] == list(map(Q,old[precursor]["contact_charge_Ah"]))
                    and controlled["terminal_work_nWh"] == old[precursor]["terminal_work_nWh"],
                    "exact zero-dwell reproduction of inherited work and contact")
        results[rate] = {"effective_cutoff_V":level,"nominal_cutoff_V":Q(old["nominal_cutoff_V"]),
                         "reference_shared_current_A":current,"fixed_work_conversion_factor":factor,
                         "opening_derivative_margins_V":gaps,"target_work_Wh_per_pair":Q(query["required_AC_Wh"])/factor,
                         "record_windows":{"at_cutoff":closed,"left_voltage_limit":strict},
                         "branches":regions,"selected_work_probes":comparison,
                         "target_dwell":minimum_dwell(plan,closed,points,scale,work,shift,Q(query["required_AC_Wh"])/factor,tick)}
    return marker | {"rates":results,"power_model":"separate evidence required"}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    context = bind()
    method = context[-1]
    if args.action=="seal":
        require(not OUT.exists(),"fresh persistence study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned persistence method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,result = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
    else:
        require(digest(result)==args.study_sha256 and load(first)==marker,"pinned first persistence outcome")
    if args.action=="audit":
        from audit_persistence import audit
        proof = audit(context,marker,load(result))
        print(encoded(proof|{"study_sha256":args.study_sha256}).decode(),end="")
        return
    value = compute(context,marker)
    if args.action=="capture":
        claim(result,value)
    else:
        require(result.read_bytes()==encoded(value),"byte-identical persistence replay")
    print(digest(result))


if __name__=="__main__":
    main()
