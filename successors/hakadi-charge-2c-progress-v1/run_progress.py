"""Project the post-2C recharge screen onto traced charge and work coordinates."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-channel-lag-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-channel-lag-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_channel_lag as prior
from run_channel_lag import I_SCALE, Quadrature, Rolling, claim, digest, downward_traces, emit, need, read
from run_charge_history import local_trace
from run_charge_power import MS_PER_HOUR, POWER_TICKS
from run_start_jitter import MICRO, allowed_starts, difference_floor, literal_starts, preparation, widened_pairs, window_key


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["channel_lag_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified channel-lag study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected, "confined verified input")
    _, inputs, _, method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same channel-lag study")
    names = ("protocol.json", "README.md", "run_progress.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, inputs, read(before), freeze


class Progress:
    def __init__(self, trace, voltage_bias_ticks, current_bias_A, max_gap, literal):
        self.trace = trace
        self.start, self.end = trace.model.times[0], trace.model.times[-1]
        self.bias = current_bias_A
        self.literal = literal
        points = [(t,v+voltage_bias_ticks,i+current_bias_A*I_SCALE) for t,v,i in trace.points]
        self.work = (Quadrature if literal else Rolling)(points,trace.model.window,max_gap)

    def charge(self, t):
        model = self.trace.model
        twice = model.charge2(t) if self.literal else model.current_at(t)[0]
        return Q(twice,2*I_SCALE*MS_PER_HOUR)

    def charge_bias(self, t):
        return self.bias*(t-self.start)/MS_PER_HOUR

    def terminal_work(self, t):
        area = self.work.area6(t) if self.literal else self.work.at(t)[0]
        return Q(area,6*POWER_TICKS*MS_PER_HOUR)

    @lru_cache(maxsize=16384)
    def window(self, a, b):
        x,y = self.charge(a),self.charge(b)
        p,q = self.charge_bias(a),self.charge_bias(b)
        return {"elapsed_ms": [a-self.start,b-self.start],
                "nominal_charge_Ah": [x+p,y+q],
                "bias_enclosed_charge_Ah": [x,y+2*q],
                "nominal_terminal_input_Wh": [self.terminal_work(a),self.terminal_work(b)]}


def mismatch(pair):
    a,b = pair[0]["bias_enclosed_charge_Ah"]
    c,d = pair[1]["bias_enclosed_charge_Ah"]
    return [c-b,d-a]


def merge_ranges(rows):
    return {k:[min(r[k][0] for r in rows),max(r[k][1] for r in rows)] for k in rows[0]}


def project(plan, traces, coordinates, cap, target, tolerance, n, literal):
    domain_fn = literal_starts if literal else allowed_starts
    minimum = ceil(MICRO*target)
    parts = preparation(traces,cap-1,minimum,domain_fn,literal)

    @lru_cache(maxsize=16384)
    def upper(index,a,b):
        power = traces[index].model.power
        return power.bound(a,b,power.mark(a),power.mark(b))

    rows = []
    for u,v in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],minimum,literal):
        x,y = window_key(u.base),window_key(v.base)
        if difference_floor(u,v) > tolerance or upper(*x)+upper(*y) < target:
            continue
        rows.append((coordinates[x[0]].window(x[1],x[2]),coordinates[y[0]].window(y[1],y[2])))
    need(rows, "a robust witness requires nonempty outer coverage")
    gaps = [mismatch(row) for row in rows]
    return {"start_pieces":len(parts),"surviving_pair_boxes":len(rows),
            "per_cell_outer_bounds":[merge_ranges(col) for col in zip(*rows,strict=True)],
            "cell_2_minus_cell_1_charge_outer_Ah":[min(a for a,_ in gaps),max(b for _,b in gaps)],
            "absolute_charge_mismatch_lower_Ah":min(max(Q(0),a,-b) for a,b in gaps),
            "pack_nominal_terminal_input_outer_Wh":[n*fn(sum(p["nominal_terminal_input_Wh"][j] for p in row) for row in rows)
                                                    for j,fn in enumerate((min,max))]}


def build(plan, inputs, before, marker, literal=False):
    n = before["count"]
    tick = Q(before["voltage_tick_V"])
    bias_v,bias_i = Q(before["voltage_bias_bound_V"]),Q(before["current_bias_bound_A"])
    tolerance = Q(before["tolerance_A"])-2*bias_i
    target = (Q(before["base_pack_terminal_requirement_W"])+Q(before["reserve_W"]))/n
    anchor = next(c for c in before["cases"] if c["voltage_to_current_lag_radius_ms"] == plan["inherited_lag_radius_ms"])
    mincap,maxcap = map(Q,anchor["closed_cap_interval_V"])
    need(anchor["witness_status_at_upper_cap"] == "attained" and 2*bias_v == tick and tolerance > 0,
         "same robust witness and sensor conditions")
    archive = downward_traces(inputs,bias_v/tick,bias_i*I_SCALE,literal)
    indexes = [row["trace_index"] for row in before["archive"]]
    traces = [local_trace(archive[i],j) for j,i in enumerate(indexes)]
    need([t.cell for t in traces] == [1,2] and sum(len(t.points) for t in traces) == before["post_2c_samples"],
         "same complete recharge phases")
    _,phase,_,_,_ = inputs
    max_gap = phase["maximum_observed_gap_ms"]
    coordinates = [Progress(t,bias_v/tick,bias_i,max_gap,literal) for t in traces]
    starts = list(map(Q,before["nominal_start_ms"]))
    radius = Q(before["attained_start_radius_ms"])
    witness = [p.window(s-radius,s+radius) for p,s in zip(coordinates,starts,strict=True)]
    totals = [p.window(p.end,p.end) for p in coordinates]
    cases = []
    for cap_value in plan["caps_ticks"]:
        cap = Q(cap_value)
        need(mincap <= cap*tick <= maxcap, "tested cap supports the inherited robust witness")
        proof = project(plan,traces,coordinates,cap,target,tolerance,n,literal)
        for covered,certified in zip(proof["per_cell_outer_bounds"],witness,strict=True):
            need(all(a <= certified[k][0] <= certified[k][1] <= b for k,(a,b) in covered.items()),
                 "outer bounds cover every independently shifted witness start")
        cases.append({"cap_ticks":cap,**proof})
        print(f"Checked {cap} ticks: {proof['surviving_pair_boxes']} surviving nominal pair boxes",
              file=sys.stderr,flush=True)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V",
              "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W", "preceding_discharge_label_C",
              "post_2c_samples", "attained_start_radius_ms")
    return marker | {k: before[k] for k in fields} | {"count":n,"required_pair_W":target,"archive":before["archive"],
                     "per_cell_observed_phase_totals":totals,"witness_start_progress_bounds":witness,
                     "witness_cell_2_minus_cell_1_charge_Ah":mismatch(witness),
                     "witness_pack_nominal_terminal_input_Wh":[n*sum(row["nominal_terminal_input_Wh"][j] for row in witness)
                                                               for j in (0,1)],
                     "cases":cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh archive charge progress study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned progress method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first, study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned progress result")
    result = build(*inputs,marker,literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same charge-coordinate bounds and witness")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "caps_checked":len(result["cases"]),"post_2c_samples":result["post_2c_samples"],
                                      "surviving_pair_boxes":sum(c["surviving_pair_boxes"] for c in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
