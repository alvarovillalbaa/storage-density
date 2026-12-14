"""Bound the tolerance needed to reach the independent power-only counts."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-quarter-tolerance-v1")
HALVES = HERE.with_name("hakadi-charge-half-window-v1")
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_tolerance as prior
from run_tolerance import allowed_starts, claim, digest, emit, evaluate, literal_starts, need, read, trace_inputs, value


def bind():
    plan = read(HERE/"protocol.json")
    _,inputs,_,sizing,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==plan["tolerance_study_sha256"] and read(prior.FREEZE)==method,"same fixed-threshold study")
    result = read(before)
    need(result["freeze_sha256"]==digest(prior.FREEZE),"bound fixed-threshold freeze")
    half = HALVES/"results/study.json"
    sources = method["source_sha256"] | {
        str((PREVIOUS/name).relative_to(ROOT)):h for name,h in method["files_sha256"].items()
    }
    for path in (prior.FREEZE,before,PREVIOUS/"results/first-attempt.json"):
        sources[str(path.relative_to(ROOT))] = digest(path)
    need(digest(half)==sources[str(half.relative_to(ROOT))],"bound half-window support")
    files = ("protocol.json","README.md","run_critical.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,sizing,result,read(half),freeze


def seed_starts(rule, names, sizing, halves):
    cap,count = rule["cap_ticks"],rule["count"]
    if rule["method"]=="independent_power":
        probe = sizing["voltage_brackets"][str(count)]["first_admitted_voltage_ticks"]
        rows = sizing["probes"][str(probe)]["attaining_windows"]
        return [(names[row["file"]],Q(row["start_ms"])) for row in rows]
    need(rule["method"]=="half_window_support","registered seed method")
    rows = halves["cases"][str(cap)]["witness"]["windows"]
    return [(row["trace"],sum(map(Q,row["start_piece_ms"]))/2) for row in rows]


def seed_witness(rule, traces, starts, requirement, literal):
    rows = []
    domains = literal_starts if literal else allowed_starts
    for i,start in sorted(starts,key=lambda row:traces[row[0]].cell):
        trace = traces[i]
        model = trace.model
        need(any(a<=start<=b for a,b in domains(trace.points,rule["cap_ticks"],model.window)),
             "seed full window obeys selected voltage cap")
        rows.append({"trace_index":i,"start_ms":start,"mean_terminal_power_W":model.power.mark(start)[0],
                     "quarter_means_A":tuple(value(model,start+j*(model.window//4),model.window//4,literal) for j in range(4))})
    need([traces[r["trace_index"]].cell for r in rows]==[1,2],"one window from each cell")
    need(sum(r["mean_terminal_power_W"] for r in rows)>=requirement,"seed clears the TalTech power floor")
    mismatch = max(abs(a-b) for a,b in zip(*(w["quarter_means_A"] for w in rows),strict=True))
    return mismatch,rows


def build(plan, inputs, sizing, previous, halves, marker, literal=False):
    traces = trace_inputs(inputs,literal)
    total = Q(previous["pack_terminal_requirement_W"])
    samples = sum(len(t.points) for t in traces)
    need(samples==previous["source_samples"],"same archived recharge samples")
    names = {entry["name"]:i for i,entry in enumerate(inputs[2])}
    old = {row["cap_ticks"]:row for row in previous["cases"] if row["lower_count_trial"] is not None}
    need({r["cap_ticks"] for r in plan["seeds"]}==set(old),"all predecessor gaps included")
    result = []
    for rule in plan["seeds"]:
        cap,count = rule["cap_ticks"],rule["count"]
        floor = Q(previous["tolerance_A"])
        need(old[cap]["power_only_lower_count"]==count and old[cap]["lower_count_trial"]["status"]=="excluded",
             "same prior low-count exclusion")
        need(Q(old[cap]["lower_count_trial"]["required_pair_W"])==total/count,"same low-count power target")
        starts = seed_starts(rule,names,sizing,halves)
        seed,seed_rows = seed_witness(rule,traces,starts,total/count,literal)
        need(seed>floor,"seed respects the inherited exclusion")
        search = plan | {"tolerance_A":seed+Q(plan["target_bracket_width_A"])}
        trial = evaluate(search,traces,cap,total/count,literal)
        need(trial["status"]!="excluded","registered seed is feasible in the search")
        bracket = trial["minimum_worst_quarter_difference_A"]
        low = max(floor,bracket[0]) if bracket is not None else floor
        high,attaining = seed,seed_rows
        if bracket is not None and bracket[1]<high:
            high,attaining = bracket[1],trial["witness"]
        need(low<=high,"valid critical tolerance bracket")
        result.append({"cap_ticks":cap,"count":count,"required_pair_W":total/count,
                       "minimum_worst_quarter_difference_A":[low,high],"witness":attaining,
                       "seed_worst_quarter_difference_A":seed,"seed_witness":seed_rows,"search":trial,
                       "target_width_met":high-low<=Q(plan["target_bracket_width_A"])})
        print(f"Checked {cap} voltage ticks: {float(1000000*low):.3f}–{float(1000000*high):.3f} microamps",
              file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":previous["charge_window_ms"],"quarter_ms":previous["quarter_ms"],
                     "source_samples":samples,"pack_terminal_requirement_W":total,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh critical tolerance study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned critical tolerance method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned critical tolerance result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same critical tolerance brackets and seeds")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "target_width_cases":sum(r["target_width_met"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
