"""Find the first archive cap with a fixed pack-terminal power reserve."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-power-headroom-v1")
QUARTERS = HERE.with_name("hakadi-charge-quarter-window-v1")
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_headroom as prior
from run_headroom import claim, digest, emit, need, read, trace_inputs
from run_voltage_tolerance import evaluate, seed_starts


def bind():
    plan = read(HERE/"protocol.json")
    _,inputs,voltage,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==plan["headroom_study_sha256"] and read(prior.FREEZE)==method,"same fixed-cap headroom result")
    result = read(before)
    need(result["freeze_sha256"]==digest(prior.FREEZE),"bound headroom freeze")
    quarter = QUARTERS/"results/study.json"
    sources = method["source_sha256"] | {
        str((PREVIOUS/name).relative_to(ROOT)):h for name,h in method["files_sha256"].items()
    }
    for path in (prior.FREEZE,before,PREVIOUS/"results/first-attempt.json"):
        sources[str(path.relative_to(ROOT))] = digest(path)
    need(digest(quarter)==sources[str(quarter.relative_to(ROOT))],"bound inherited quarter support")
    files = ("protocol.json","README.md","run_reserve.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,voltage,result,read(quarter),freeze


def build(plan, inputs, voltage, headroom, quarters, marker, literal=False):
    total = Q(headroom["pack_terminal_requirement_W"])
    reserve = Q(plan["reserve_W"])
    need(Q(plan["tolerance_A"])==Q(headroom["tolerance_A"])==Q(voltage["tolerance_A"]),"same quarter tolerance")
    need(Q(voltage["pack_terminal_requirement_W"])==Q(quarters["pack_terminal_requirement_W"])==total,
         "same fixed dispatch requirement")
    traces = trace_inputs(inputs,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==voltage["source_samples"]==headroom["source_samples"],"same archive sample count")
    result = []
    for rule in plan["cases"]:
        n = rule["count"]
        crossover = next(r for r in voltage["cases"] if r["count"]==n)
        need(crossover["grid_minimum_closed"] and Q(crossover["required_pair_W"])*n==total,"same original power crossover")
        observed = [r for r in headroom["cases"] if r["count"]==n]
        excluded = [r["cap_ticks"] for r in observed if Q(r["max_pack_power_margin_enclosure_W"][1])<reserve]
        floor = max([crossover["last_excluded_cap_ticks"],*excluded])+1
        attaining = [r for r in observed if Q(r["max_pack_power_margin_enclosure_W"][0])>=reserve]
        if attaining:
            row = min(attaining,key=lambda r:r["cap_ticks"])
            seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in row["witness"])
        else:
            row = next(r for r in quarters["cases"] if r["cap_ticks"]==rule["quarter_witness_cap_ticks"])
            need(row["count"]==n,"inherited upper support uses the same string count")
            seed = seed_starts(row)
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per recorded cell")
        target = (total+reserve)/n
        proof = evaluate(plan,traces,target,floor,seed,literal)
        margin = n*sum(w["mean_terminal_power_W"] for w in proof["witness"])-total
        need(margin>=reserve,"attaining pair supplies the declared reserve")
        result.append({"count":n,"required_pair_W":target,"first_original_cap_ticks":crossover["first_attained_cap_ticks"],
                       "prior_last_excluded_cap_ticks":floor-1,"witness_pack_terminal_power_margin_W":margin,**proof})
        print(f"Checked {n} strings: {proof['last_excluded_cap_ticks']}–{proof['first_attained_cap_ticks']} voltage ticks",
              file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":headroom["charge_window_ms"],"quarter_ms":headroom["quarter_ms"],
                     "tolerance_A":Q(plan["tolerance_A"]),"voltage_tick_V":Q(headroom["voltage_tick_V"]),
                     "source_samples":samples,"base_pack_terminal_requirement_W":total,"reserve_W":reserve,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh power reserve frontier")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned power-reserve method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned power-reserve result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same power-reserve brackets and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "closed_grid_minima":sum(r["grid_minimum_closed"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
