"""Certify a four-quarter mismatch threshold without exact half-current constraints."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
FRONTIER = HERE.with_name("hakadi-charge-quarter-frontier-v1")
QUARTERS = HERE.with_name("hakadi-charge-quarter-window-v1")
SIZING = HERE.with_name("hakadi-charge-voltage-sizing-v1")
RECEIPTS = OWNER/"docs/results/2026/12-03"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(FRONTIER))
import run_frontier as prior
from run_frontier import intersecting_pairs, trace_inputs
from run_exact import MICRO, allowed_starts, bounds, claim, digest, emit, literal_starts, need, preparation, read, value, window_key


def bind():
    plan = read(HERE/"protocol.json")
    sources = {}
    for label,filename,folder in (
        ("frontier","hakadi-charge-quarter-frontier-verification.json",FRONTIER),
        ("independent_power_sizing","hakadi-charge-voltage-sizing-verification.json",SIZING),
    ):
        path = RECEIPTS/filename
        receipt = read(path)
        pin = plan[f"{label}_receipt_sha256"]
        need(pin==digest(path) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
             f"verified {label} evidence")
        need(digest(folder/"freeze.json")==receipt["freeze_sha256"] and digest(folder/"results/study.json")==receipt["study_sha256"],
             f"same {label} result")
        for name,expected in receipt["files_sha256_from_research_root"].items():
            src = ROOT/name
            need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
            sources[name] = expected
        sources[str(path.relative_to(ROOT))] = pin
    _,inputs,_,method = prior.bind()
    need(method==read(prior.FREEZE),"same exact frontier method")
    need(str((QUARTERS/"results/study.json").relative_to(ROOT)) in sources,"pinned inherited quarter witnesses")
    files = ("protocol.json","README.md","run_tolerance.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(QUARTERS/"results/study.json"),read(SIZING/"results/study.json"),freeze


def difference_floor(a, b):
    return max(Q(0),*(max(low1-high2,low2-high1)
                        for (low1,high1),(low2,high2) in zip(a.quarters,b.quarters,strict=True)))


def widened_pairs(parts, tolerance, scale, minimum, literal):
    original = {part.base:part for part in parts}
    pad = tolerance/2
    widened = [p._replace(quarters=tuple((a-pad,b+pad) for a,b in p.quarters)) for p in parts]
    for p,q in intersecting_pairs(widened,scale,minimum,literal):
        yield original[p.base],original[q.base]


def evaluate(plan, traces, cap, target, literal):
    tolerance = Q(plan["tolerance_A"])
    width_goal = Q(plan["target_bracket_width_A"])
    minimum = ceil(MICRO*target)
    parts = preparation(traces,cap,minimum,literal_starts if literal else allowed_starts,literal)
    queue = []
    best = None
    refinements = 0

    @lru_cache(maxsize=8192)
    def power_upper(index, a, b):
        model = traces[index].model.power
        return model.bound(a,b,model.mark(a),model.mark(b))

    @lru_cache(maxsize=8192)
    def sample(index, start):
        model = traces[index].model
        span = model.window//4
        power = model.power.mark(start)[0]
        means = tuple(value(model,start+j*span,span,literal) for j in range(4))
        return power,means

    def enqueue(a, b):
        if a.base.upper+b.base.upper<minimum:
            return
        lower = difference_floor(a,b)
        if lower<=tolerance and power_upper(*window_key(a.base))+power_upper(*window_key(b.base))>=target:
            heappush(queue,(lower,window_key(a.base),window_key(b.base),a,b))

    for a,b in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],minimum,literal):
        enqueue(a,b)
    initial = len(queue)
    while queue and refinements<plan["maximum_subdivisions_per_case"]:
        if best is not None and best[0]-queue[0][0]<=width_goal:
            break
        _,_,_,a,b = heappop(queue)
        boxes = (a.base,b.base)
        starts = [sorted({p.start,Q(p.start+p.stop,2),p.stop}) for p in boxes]
        for x,y in product(*starts):
            powers,means = zip(sample(a.base.trace,x),sample(b.base.trace,y),strict=True)
            if sum(powers)<target:
                continue
            gaps = tuple(i-j for i,j in zip(*means,strict=True))
            worst = max(map(abs,gaps))
            if worst<=tolerance:
                order = (worst,a.base.trace,x,b.base.trace,y)
                if best is None or order<best:
                    best = order
        widths = [p.stop-p.start for p in boxes]
        if max(widths)==0:
            continue
        axis = 0 if widths[0]>=widths[1] else 1
        p = boxes[axis]
        trace = traces[p.trace]
        mid = Q(p.start+p.stop,2)
        for x,y in ((p.start,mid),(mid,p.stop)):
            child = bounds(trace,trace.piece(x,y),literal)
            enqueue(child,b) if axis==0 else enqueue(a,child)
        refinements += 1
    witness = interval = None
    if best is not None:
        high,first,x,second,y = best
        low = min(high,queue[0][0]) if queue else high
        interval = [low,high]
        witness = []
        for i,start in ((first,x),(second,y)):
            p,means = sample(i,start)
            witness.append({"trace_index":i,"start_ms":start,"mean_terminal_power_W":p,"quarter_means_A":means})
    outcome = "witness" if best is not None else "unresolved" if queue else "excluded"
    return {"status":outcome,"required_pair_W":target,"start_pieces":len(parts),
            "initial_competitive_pairs":initial,"subdivisions":refinements,"remaining_boxes":len(queue),
            "minimum_worst_quarter_difference_A":interval,"witness":witness}


def build(plan, inputs, quarters, sizing, marker, literal=False):
    traces = trace_inputs(inputs,literal)
    samples = sum(len(t.points) for t in traces)
    tolerance = Q(plan["tolerance_A"])
    total = Q(quarters["pack_terminal_requirement_W"])
    need(samples==quarters["source_samples"] and quarters["charge_window_ms"]==10000 and quarters["quarter_ms"]==2500,
         "same samples and windows")
    need(Q(sizing["minimum_dispatch_charge_AC_W"])*Q(9,10)==total and Q(sizing["unrestricted_pair_power_enclosure_W"][1])<total/79,
         "same terminal power and unconditional exclusion through 79 strings")
    rows = []
    for row in quarters["cases"]:
        cap = row["cap_ticks"]
        upper = row["count"]
        upper_difference = Q(row["minimum_worst_quarter_difference_A"][1])
        need(row["witness"] is not None and upper_difference<=tolerance and Q(row["required_pair_W"])==total/upper,
             "inherited tolerance witness at the same required power")
        excluded = [int(n) for n,b in sizing["voltage_brackets"].items() if cap<=b["last_excluded_voltage_ticks"]]
        lower = max([79,*excluded])+1
        need(lower<=upper<=lower+1,"adjacent power lower and inherited witness counts")
        trial = evaluate(plan,traces,cap,total/lower,literal) if lower<upper else None
        status = trial["status"] if trial is not None else "inherited"
        count = lower if status in ("inherited","witness") else upper if status=="excluded" else None
        rows.append({"cap_ticks":cap,"power_only_lower_count":lower,"inherited_witness_count":upper,
                     "inherited_worst_quarter_upper_A":upper_difference,"minimum_count":count,"lower_count_trial":trial})
        print(f"Checked {cap} voltage ticks: {status}",file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":10000,"quarter_ms":2500,"tolerance_A":tolerance,
                     "source_samples":samples,"pack_terminal_requirement_W":total,"cases":rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh tolerance study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned tolerance method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned tolerance result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same quarter tolerance decision and witness")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"caps_checked":len(result["cases"]),
                                      "new_cases_checked":sum(r["lower_count_trial"] is not None for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
