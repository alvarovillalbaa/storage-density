"""Certify which voltage-side trigger differences affect series-pair work."""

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
TOOL = OWNER/"tools/verify_hakadi_persistence_pair_export.py"
OUT = HERE/"results"
FREEZE = HERE/"freeze.json"
sys.path.insert(0,str(CONTINUOUS))
from run_cutoff import bind as bind_continuous, claim, curves_for, digest, enclosure, encoded, load, require
from audit import Slice


def bind():
    plan = load(HERE/"protocol.json")
    receipt = load(RECEIPT)
    require(plan["predecessor_receipt_sha256"]==digest(RECEIPT)
            and receipt["status"]==receipt["independent_audit"]["status"]=="PASS","pinned persistence verification")
    parents = {WORKSPACE/p:h for p,h in receipt["files_sha256"].items()}
    require(all(digest(p)==h for p,h in parents.items()),"same checked payload")
    result = PRIOR/"results/study.json"
    prior = load(result)
    require(digest(result)==receipt["study_sha256"] and prior["freeze_sha256"]==receipt["freeze_sha256"]
            and prior["study"]=="en02/hakadi-cutoff-persistence/1.0.0","known persistence outcomes")
    _, model, _, _, samples, previous_method = bind_continuous()
    require(load(CONTINUOUS/"freeze.json")==previous_method,"same archived support")
    parents.update({k:digest(k) for k in (RECEIPT,TOOL)})
    names = ("README.md","protocol.json","run_cutoff.py")
    method = {"study":plan["study"],"binding_sha256":{str(p.relative_to(WORKSPACE)):h for p,h in parents.items()},
              "files_sha256":{p:digest(HERE/p) for p in names}}
    return model,samples,prior,method


def work_at(stop, shifts, prefix):
    a = [w(s) for s,w in zip(shifts,prefix)]
    b = [w(stop+s) for s,w in zip(shifts,prefix)]
    return (sum(x[0]-y[1] for x,y in zip(b,a)),sum(x[1]-y[0] for x,y in zip(b,a)))


def classify(case, shifts, prefix, voltage, scale, tick):
    a,b = [t*scale for t in map(Q,case["range_equivalent_s"])]
    ends = {}
    winners = {}
    for key in ("at_cutoff_start_Ah","left_voltage_start_Ah"):
        cell = list(map(Q,case[key]))
        initials = [min(x-s for x,s in zip(cell,shift)) for shift in shifts]
        ends[key] = initials
        at_start = [work_at(q+a,s,prefix) for q,s in zip(initials,shifts)]
        at_end = [work_at(q+b,s,prefix) for q,s in zip(initials,shifts)]
        winners[key] = next((i for i in (0,1) if at_end[i][1] < at_start[1-i][0]),None)
    result = case | {"winning_advance_cell":{k:None if i is None else i+1 for k,i in winners.items()},
                     "status":"unresolved","left_minus_equal_terminal_work_nWh":None}
    i,j = winners["at_cutoff_start_Ah"],winners["left_voltage_start_Ah"]
    if i is None or j is None or i!=j:
        return result
    earlier,later = ends["at_cutoff_start_Ah"][i],ends["left_voltage_start_Ah"][i]
    require(later>=earlier,"lower cutoff cannot reduce the qualifying prefix")
    band = [0,0]
    if later>earlier:
        values = [v(earlier+a+s,later+b+s) for v,s in zip(voltage,shifts[i])]
        bounds = tuple(sum(x)*(later-earlier) for x in zip(*values))
        require(bounds[0]>0,"positive work on every additional admitted prefix")
        band = enclosure(bounds,tick)
    return result | {"status":"positive_work_jump" if later>earlier else "equal_pair_work",
                     "left_minus_equal_terminal_work_nWh":band,
                     "extra_common_charge_Ah":later-earlier}


def compute(context, marker, literal=False):
    model,samples,prior,_ = context
    shift = Q(model["maximum_initial_advance_mAh"],1000)
    tick = Q(model["work_quantum_Wh"])
    shifts = ((shift,Q(0)),(Q(0),shift))
    rates = {}
    for rate,src in prior["rates"].items():
        scale = Q(src["reference_shared_current_A"])/3600
        if literal:
            traces = [Slice(samples[rate,i]) for i in (1,2)]
            prefix = [cache(t.at_charge) for t in traces]
            voltages = [lambda a,b,t=t:t.voltages((a,b)) for t in traces]
        else:
            traces,prefix,current = curves_for(samples,rate,model["charge_inversion_bits"])
            require(current/3600==scale,"same equivalent clock")
            voltages = [t.local_voltage_range for t in traces]
        rates[rate] = [classify(case,shifts,prefix,voltages,scale,tick) for case in src["branches"]]
    return marker | {"rates":rates}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    context = bind()
    method = context[-1]
    if args.action=="seal":
        require(not OUT.exists(),"fresh pair persistence study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned pair persistence method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,result = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
    else:
        require(digest(result)==args.study_sha256 and load(first)==marker,"pinned first pair persistence outcome")
    if args.action=="audit":
        literal = compute(context,marker,literal=True)
        require(result.read_bytes()==encoded(literal),"independent work enclosure and branch classifications")
        cases = [row for rows in literal["rates"].values() for row in rows]
        outcome = {"status":"PASS","study_sha256":args.study_sha256,"branches_checked":len(cases),
                   "equal_pair_work":sum(p["status"]=="equal_pair_work" for p in cases),
                   "positive_work_jumps":sum(p["status"]=="positive_work_jump" for p in cases),
                   "unresolved":sum(p["status"]=="unresolved" for p in cases)}
        print(encoded(outcome).decode(),end="")
        return
    value = compute(context,marker)
    if args.action=="capture":
        claim(result,value)
    else:
        require(result.read_bytes()==encoded(value),"byte-identical pair persistence replay")
    print(digest(result))


if __name__=="__main__":
    main()
