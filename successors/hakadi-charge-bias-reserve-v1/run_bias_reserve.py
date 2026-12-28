"""Recompute the reserve frontier under bounded static measurement biases."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-power-headroom-v1.2")
FRONTIER = HERE.with_name("hakadi-charge-quarter-frontier-v1")
RECEIPTS = OWNER/"docs/results/2026/12-03"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_reserve_search as prior
from run_headroom import evaluate as maximize_power
from run_reserve_search import claim, digest, emit, evaluate, need, read, seed_starts
from run_exact import I_SCALE, LiteralMeans, MeanMarks, Trace, phase, source_phase, value
from run_voltage_tolerance import RollingVoltage, literal_max_voltage


def bind():
    plan = read(HERE/"protocol.json")
    sources = {}
    for label,filename,folder in (
        ("reserve","hakadi-charge-power-reserve-verification.json",PREVIOUS),
        ("exact_frontier","hakadi-charge-quarter-frontier-verification.json",FRONTIER),
    ):
        path = RECEIPTS/filename
        receipt = read(path)
        pin = plan[f"{label}_verification_sha256"]
        need(pin==digest(path) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
             f"verified {label} evidence")
        need(digest(folder/"freeze.json")==receipt["freeze_sha256"] and digest(folder/"results/study.json")==receipt["study_sha256"],
             f"same {label} result")
        for name,expected in receipt["files_sha256_from_research_root"].items():
            src = ROOT/name
            need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
            sources[name] = expected
        sources[str(path.relative_to(ROOT))] = pin
    _,_,inputs,_,_,quarters,method = prior.bind()
    need(method==read(prior.FREEZE),"bound nominal reserve method")
    files = ("protocol.json","README.md","run_bias_reserve.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,quarters,read(PREVIOUS/"results/study.json"),read(FRONTIER/"results/study.json"),freeze


def downward_traces(inputs, drop_v_ticks, drop_i_ticks, literal):
    _,rq,entries,_,source = inputs
    traces = []
    for index,entry in enumerate(entries):
        if literal:
            rows = source_phase(entry,rq["selection"])
            points = [(t,v,i) for _,t,v,i in rows]
            old = next(x for x in source["recharges"] if x["file"]==entry["name"])
            need([rows[0][0],rows[-1][0]]==old["csv_rows_inclusive"] and len(points)==old["samples"],"complete literal trace extent")
        else:
            points,_,_ = phase(entry,rq)
        shifted = [(t,v-drop_v_ticks,i-drop_i_ticks) for t,v,i in points]
        need(all(v>0 and i>0 for _,v,i in shifted),"positive archive signals throughout the bias box")
        model = (LiteralMeans if literal else MeanMarks)(shifted,rq["window_ms"],rq["maximum_observed_gap_ms"])
        traces.append(Trace(index,entry["cell"],shifted,model))
    return traces


def seed_ok(traces, seed, cap, target, tolerance, literal):
    powers,means = [],[]
    for i,t in seed:
        tr = traces[i]
        if RollingVoltage(tr,literal).peak(t)>cap:
            return False
        powers.append(tr.model.power.mark(t)[0])
        span = tr.model.window//4
        means.append([value(tr.model,t+j*span,span,literal) for j in range(4)])
    return sum(powers)>=target and max(abs(i-j) for i,j in zip(*means,strict=True))<=tolerance


def build(plan, inputs, quarters, nominal, exact, marker, literal=False):
    total = Q(nominal["base_pack_terminal_requirement_W"])
    reserve = Q(nominal["reserve_W"])
    tolerance = Q(nominal["tolerance_A"])
    tick = Q(nominal["voltage_tick_V"])
    current = Q(plan["current_bias_bound_A"])
    v_drop = Q(plan["voltage_bias_bound_V"])/tick
    shift = 2*v_drop
    need(shift.denominator==1,"positive voltage peak remains on the original cap grid")
    shift = int(shift)
    traces = downward_traces(inputs,v_drop,current*I_SCALE,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==nominal["source_samples"]==exact["source_samples"],"same archive sample count")
    need(Q(exact["pack_terminal_requirement_W"])==total and Q(quarters["pack_terminal_requirement_W"])==total,
         "same nominal power floor across inherited studies")
    need(2*Q(plan["half_increment_current_bias_bound_A"])==tolerance,"independent half increments exhaust the current tolerance")
    widest = max(exact["cases"],key=lambda row:row["cap_ticks"])
    exclusion_cap = widest["cap_ticks"]
    need(widest["last_excluded_from_below"]==exact["largest_count"] and widest["first_witness_count"] is None
         and widest["first_unresolved_count"] is None,"exact equality exclusion at the widest cap")
    results = []
    for mode in plan["current_modes"]:
        need(mode in ("shared","independent"),"declared current bias model")
        allowance = 2*current if mode=="independent" else Q(0)
        nominal_tolerance = tolerance-allowance
        need(nominal_tolerance>0,"positive nominal tolerance for numerical study")
        settings = plan | {"tolerance_A":nominal_tolerance}
        for rule in plan["cases"]:
            n = rule["count"]
            original = next(row for row in nominal["cases"] if row["count"]==n)
            need(original["status"]=="attained" and original["grid_minimum_closed"],"known nominal reserve crossover")
            nominal_cap = original["first_attained_cap_ticks"]
            target = (total+reserve)/n
            upper = exclusion_cap-shift
            quarter_case = next(row for row in quarters["cases"] if row["cap_ticks"]==rule["quarter_witness_cap_ticks"]
                                and row["count"]==n)
            seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in original["witness"]) if mode=="shared" else seed_starts(quarter_case)
            need([traces[i].cell for i,_ in seed]==[1,2],"one window per observed cell")
            bound = None
            if not seed_ok(traces,seed,upper,target,nominal_tolerance,literal):
                alternative = seed_starts(quarter_case)
                need(seed_ok(traces,alternative,upper,total/n,nominal_tolerance,literal),
                     "inherited shifted pair fits the original demand at the upper cap")
                if seed_ok(traces,alternative,upper,target,nominal_tolerance,literal):
                    seed = alternative
                else:
                    width = Q(plan["upper_cap_pack_bracket_width_W"])/n
                    found = maximize_power(settings,traces,upper,total/n,nominal_tolerance,width,alternative,literal)
                    lo,hi = found["max_pair_power_enclosure_W"]
                    bound = [n*lo-total,n*hi-total]
                    if lo>=target:
                        seed = tuple((w["trace_index"],w["start_ms"]) for w in found["witness"])
                    else:
                        status = "excluded_at_upper_cap" if hi<target else "unresolved_at_upper_cap"
                        results.append({"current_bias_mode":mode,"count":n,"status":status,
                                        "robust_upper_cap_ticks":exclusion_cap,"upper_cap_pack_margin_enclosure_W":bound})
                        print(f"Checked {mode} current bias, {n} strings: {status}",file=sys.stderr,flush=True)
                        continue
            proof = evaluate(settings,traces,target,nominal_cap-shift,seed,literal)
            max_gap = proof["witness_worst_quarter_difference_A"]+allowance
            cap = proof["first_attained_cap_ticks"]+shift
            peak = max(w["peak_voltage_ticks"]+shift for w in proof["witness"])
            margin = n*sum(w["mean_terminal_power_W"] for w in proof["witness"])-total
            need(max_gap<=tolerance and peak<=cap<=exclusion_cap and margin>=reserve,"exact simultaneous worst-case requirements")
            if literal:
                for w in proof["witness"]:
                    tr = traces[w["trace_index"]]
                    start = w["start_ms"]
                    high = [(t,v+shift,i) for t,v,i in tr.points]
                    need(literal_max_voltage(high,start,start+tr.model.window)==w["peak_voltage_ticks"]+shift,
                         "separate high-voltage interpolation over the complete witness")
            row = {"current_bias_mode":mode,"count":n,"status":"attained","nominal_cap_ticks":nominal_cap,
                   "last_excluded_robust_cap_ticks":proof["last_excluded_cap_ticks"]+shift,"first_attained_robust_cap_ticks":cap,
                   "grid_minimum_closed":proof["grid_minimum_closed"],"worst_case_quarter_difference_A":max_gap,
                   "worst_case_peak_voltage_ticks":peak,"worst_case_pack_margin_W":margin,
                   "upper_cap_pack_margin_enclosure_W":bound,"negative_offset_proof":proof}
            results.append(row)
            print(f"Checked {mode} current bias, {n} strings: {row['last_excluded_robust_cap_ticks']}–{cap} voltage ticks",
                  file=sys.stderr,flush=True)
    exclusion = {"current_bias_bound_A":Q(plan["half_increment_current_bias_bound_A"]),
                 "nominal_tolerance_A":Q(0),"cap_ticks":exclusion_cap,"excluded_through_strings":exact["largest_count"]}
    return marker | {"charge_window_ms":nominal["charge_window_ms"],"quarter_ms":nominal["quarter_ms"],
                     "tolerance_A":tolerance,"voltage_tick_V":tick,"source_samples":samples,
                     "voltage_bias_bound_V":Q(plan["voltage_bias_bound_V"]),"current_bias_bound_A":current,
                     "base_pack_terminal_requirement_W":total,"reserve_W":reserve,
                     "independent_half_increment_exclusion":exclusion,"cases":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh bias reserve study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned bias study method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned bias study result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same robust cap minima and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "closed_grid_minima":sum(r.get("grid_minimum_closed",False) for r in result["cases"]),
                                      "half_increment_excluded_through_strings":result["independent_half_increment_exclusion"]["excluded_through_strings"]}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
