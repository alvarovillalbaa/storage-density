"""Screen the complete voltage-eligible charge alignment domain."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise, product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.with_name("hakadi-charge-2c-aligned-count-v1")
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_aligned_count as prior
from run_charge_power import POWER_TICKS
from run_aligned_count import (
    ChargeCoordinate, I_SCALE, MICRO, allowed_starts, bounds, claim, difference_floor, digest, downward_traces,
    emit, literal_starts, local_trace, need, project, read,
)


def bind():
    plan = read(HERE/"protocol.json")
    _,inputs,origin,previous_freeze = prior.bind()
    before = PREVIOUS/"results/study.json"
    pin = plan["bounded_study_sha256"]
    need(pin == digest(before) and read(prior.FREEZE) == previous_freeze,"pinned bounded first result")
    bounded = read(before)
    need(len(bounded["cases"]) == 2 and all(r["minimum_count_lower_bound"] == bounded["count_ceiling"]+1
                                          and not r["remaining_boxes"] for r in bounded["cases"]),
         "bounded inspection excluded all counts through its ceiling")
    sources = previous_freeze["source_sha256"].copy()
    sources.update({str((PREVIOUS/name).relative_to(ROOT)):h for name,h in previous_freeze["files_sha256"].items()})
    sources.update({str(before.relative_to(ROOT)):pin,
                    str(prior.FREEZE.relative_to(ROOT)):digest(prior.FREEZE),
                    str((PREVIOUS/"results/first-attempt.json").relative_to(ROOT)):
                        digest(PREVIOUS/"results/first-attempt.json")})
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected,"confined verified input")
    names = ("protocol.json","README.md","run_aligned_complete.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in names}}
    return plan,inputs,origin,bounded,freeze


def complete_cover(traces,coordinates,cap,tolerance,literal):
    domain = literal_starts if literal else allowed_starts
    eligible = [list(t.eligible(cap-1,domain)) for t in traces]
    need(all(eligible),"both known recharge domains are nonempty")
    intervals = [sorted(((coordinate.nominal(p.start),coordinate.nominal(p.stop),p) for p in pieces),
                        key=lambda r:(r[0],r[1],r[2].start))
                 for coordinate,pieces in zip(coordinates,eligible,strict=True)]
    left,right = intervals
    lows,highs = [x[0] for x in right],[x[1] for x in right]
    need(highs == sorted(highs),"coordinate overlap is monotone")
    knots = [sorted({t-j*(trace.model.window//4) for t in trace.model.times for j in (1,2,3)}) for trace in traces]

    @lru_cache(maxsize=16384)
    def pieces(p):
        i = p.trace
        trace = traces[i]
        native = knots[i]
        a,b = p.start,p.stop
        edges = [a,*native[bisect_right(native,a):bisect_left(native,b)],b]
        return [(coordinates[i].nominal(lo),coordinates[i].nominal(hi),bounds(trace,trace.piece(lo,hi),literal))
                for lo,hi in pairwise(edges)]

    overlaps = whole = quarters = 0
    for lo,hi,p in left:
        for _,_,q in right[bisect_left(highs,lo):bisect_right(lows,hi)]:
            overlaps += 1
            if max(p.min_amp-q.max_amp,q.min_amp-p.max_amp) > tolerance:
                continue
            whole += 1
            for (a,b,x),(c,d,y) in product(pieces(p),pieces(q)):
                if max(a,c) <= min(b,d) and difference_floor(x,y) <= tolerance:
                    quarters += 1
    minimum_power = sum(Q(min(p.lower for p in col),MICRO) for col in eligible)
    if minimum_power <= 0:
        minimum_power = sum(Q(min(v for _,v,_ in trace.points)*min(i for _,_,i in trace.points),POWER_TICKS)
                            for trace in traces)
    need(minimum_power > 0,"uniform positive power over complete voltage support")
    return {"voltage_eligible_pieces":list(map(len,eligible)),"equal_charge_overlap_boxes":overlaps,
            "whole_current_surviving_boxes":whole,"quarter_current_surviving_boxes":quarters,
            "uniform_pair_power_lower_W":minimum_power}


def build(plan,inputs,origin,bounded,marker,literal=False):
    bias_v,bias_i = Q(origin["voltage_bias_bound_V"]),Q(origin["current_bias_bound_A"])
    tick = Q(origin["voltage_tick_V"])
    tolerance = Q(origin["tolerance_A"])-2*bias_i
    floor = Q(origin["base_pack_terminal_requirement_W"])+Q(origin["reserve_W"])
    archive = downward_traces(inputs,bias_v/tick,bias_i*I_SCALE,literal)
    _,_,entries,_,_ = inputs
    by_name = {r["name"]:t for r,t in zip(entries,archive,strict=True)}
    traces = [local_trace(by_name[r["source_name"]],i) for i,r in enumerate(origin["traces"])]
    need([t.cell for t in traces] == [1,2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"],
         "same measured post-2C phases")
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    coordinates = [ChargeCoordinate(t,p,bias_i,literal) for t,p in zip(traces,prefixes,strict=True)]
    caps = plan["caps_ticks_descending"]
    need(caps == sorted(set(caps),reverse=True) and set(caps) == {r["cap_ticks"] for r in bounded["cases"]},
         "same caps from broad to narrow")
    cases = []
    for cap in caps:
        row = {"cap_ticks":cap}
        if cases and cases[-1]["all_finite_counts_excluded"]:
            row |= {"all_finite_counts_excluded":True,"inherited_exclusion_cap_ticks":cases[-1]["cap_ticks"]}
        else:
            proof = complete_cover(traces,coordinates,cap,tolerance,literal)
            row |= proof|{"all_finite_counts_excluded":proof["quarter_current_surviving_boxes"] == 0}
            if not row["all_finite_counts_excluded"]:
                ceiling = ceil(floor/proof["uniform_pair_power_lower_W"])
                count = project(plan|{"count_ceiling":ceiling},traces,coordinates,cap,floor,tolerance,literal)
                row |= {"complete_count_ceiling":ceiling,"count_search":count,
                        "all_finite_counts_excluded":count["minimum_count_lower_bound"] > ceiling}
        cases.append(row)
        print(f"Checked {cap} ticks: all finite counts excluded {row['all_finite_counts_excluded']}",file=sys.stderr,flush=True)
    fields = ("charge_window_ms","quarter_ms","voltage_tick_V","current_bias_bound_A","voltage_bias_bound_V",
              "tolerance_A","base_pack_terminal_requirement_W","reserve_W","preceding_discharge_label_C","post_2c_samples")
    return marker|{k:origin[k] for k in fields}|{"bounded_ceiling":bounded["count_ceiling"],"cases":cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not OUT.exists(),"fresh complete alignment study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned complete alignment method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256,"pinned complete alignment result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result) == study.read_bytes(),"same full-domain compatibility bounds")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "caps_checked":len(result["cases"]),"post_2c_samples":result["post_2c_samples"],
                                      "caps_excluded_at_all_finite_counts":sum(r["all_finite_counts_excluded"]
                                                                               for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
