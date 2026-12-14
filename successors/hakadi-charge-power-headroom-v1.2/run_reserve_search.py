"""Verify an upper-cap witness before searching the 1 W reserve frontier."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
FAILED = HERE.with_name("hakadi-charge-power-headroom-v1.1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-power-headroom-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(FAILED))
import run_reserve as prior
from run_headroom import evaluate as maximize_power
from run_reserve import claim, digest, emit, evaluate, need, read, seed_starts, trace_inputs


def bind():
    plan = read(HERE/"protocol.json")
    previous_plan,inputs,voltage,headroom,quarters,method = prior.bind()
    receipt = read(RECEIPT)
    pin = plan["headroom_verification_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified fixed-cap headroom")
    need(receipt["study_sha256"]==previous_plan["headroom_study_sha256"],"same fixed-cap headroom outcome")
    failed = FAILED/"results/failure.json"
    first = FAILED/"results/first-attempt.json"
    record = read(failed)
    need(digest(prior.FREEZE)==plan["preceding_attempt_freeze_sha256"]==record["freeze_sha256"]
         and read(prior.FREEZE)==method and digest(first)==record["first_attempt_sha256"]
         and record["status"]=="seed_power_below_reserve","same failed first reserve attempt")
    sources = method["source_sha256"] | {
        str((FAILED/name).relative_to(ROOT)):h for name,h in method["files_sha256"].items()
    } | receipt["files_sha256_from_research_root"]
    for path in (RECEIPT,prior.FREEZE,first,failed):
        sources[str(path.relative_to(ROOT))] = digest(path)
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    files = ("protocol.json","README.md","run_reserve_search.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,previous_plan,inputs,voltage,headroom,quarters,freeze


def build(plan, previous_plan, inputs, voltage, headroom, quarters, marker, literal=False):
    total = Q(headroom["pack_terminal_requirement_W"])
    tolerance = Q(headroom["tolerance_A"])
    reserve = Q(previous_plan["reserve_W"])
    width = Q(plan["upper_cap_pack_bracket_width_W"])
    need(tolerance==Q(previous_plan["tolerance_A"])==Q(voltage["tolerance_A"]),"same quarter tolerance")
    need(Q(voltage["pack_terminal_requirement_W"])==Q(quarters["pack_terminal_requirement_W"])==total,
         "same fixed dispatch requirement")
    traces = trace_inputs(inputs,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==voltage["source_samples"]==headroom["source_samples"],"same archive sample count")
    result = []
    for rule in previous_plan["cases"]:
        n = rule["count"]
        upper_cap = rule["quarter_witness_cap_ticks"]
        crossover = next(r for r in voltage["cases"] if r["count"]==n)
        need(crossover["grid_minimum_closed"] and Q(crossover["required_pair_W"])*n==total,"same original power crossover")
        observed = [r for r in headroom["cases"] if r["count"]==n]
        excluded = [r["cap_ticks"] for r in observed if Q(r["max_pack_power_margin_enclosure_W"][1])<reserve]
        floor = max([crossover["last_excluded_cap_ticks"],*excluded])+1
        attaining = [r for r in observed if Q(r["max_pack_power_margin_enclosure_W"][0])>=reserve]
        upper_search = None
        target = (total+reserve)/n
        if attaining:
            row = min(attaining,key=lambda r:r["cap_ticks"])
            seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in row["witness"])
        else:
            row = next(r for r in quarters["cases"] if r["cap_ticks"]==upper_cap and r["count"]==n)
            seed = seed_starts(row)
            pair_power = sum(traces[i].model.power.mark(t)[0] for i,t in seed)
            if pair_power<target:
                upper_search = maximize_power(previous_plan,traces,upper_cap,total/n,tolerance,width/n,seed,literal)
                low,high = [n*p-total for p in upper_search["max_pair_power_enclosure_W"]]
                upper_search = upper_search | {"cap_ticks":upper_cap,"max_pack_power_margin_enclosure_W":[low,high]}
                if low>=reserve:
                    seed = tuple((w["trace_index"],w["start_ms"]) for w in upper_search["witness"])
                else:
                    status = "excluded_at_upper_cap" if high<reserve else "upper_cap_unresolved"
                    result.append({"count":n,"status":status,"upper_cap_search":upper_search})
                    print(f"Checked {n} strings: {status}",file=sys.stderr,flush=True)
                    continue
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per recorded cell")
        proof = evaluate(previous_plan,traces,target,floor,seed,literal)
        margin = n*sum(w["mean_terminal_power_W"] for w in proof["witness"])-total
        need(margin>=reserve and proof["seed_cap_ticks"]<=upper_cap,"attaining pair supplies the reserve within the registered cap")
        result.append({"count":n,"status":"attained","required_pair_W":target,
                       "first_original_cap_ticks":crossover["first_attained_cap_ticks"],
                       "prior_last_excluded_cap_ticks":floor-1,"witness_pack_terminal_power_margin_W":margin,
                       "upper_cap_search":upper_search,**proof})
        print(f"Checked {n} strings: {proof['last_excluded_cap_ticks']}–{proof['first_attained_cap_ticks']} voltage ticks",
              file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":headroom["charge_window_ms"],"quarter_ms":headroom["quarter_ms"],
                     "tolerance_A":tolerance,"voltage_tick_V":Q(headroom["voltage_tick_V"]),
                     "source_samples":samples,"base_pack_terminal_requirement_W":total,"reserve_W":reserve,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh corrected reserve frontier")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned corrected reserve method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned corrected reserve result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same corrected reserve brackets and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,"source_samples":result["source_samples"],
                                      "cases_checked":len(result["cases"]),
                                      "closed_grid_minima":sum(r.get("grid_minimum_closed",False) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
