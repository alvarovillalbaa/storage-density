"""Rebase post-2C charge-coordinate bounds through the preceding stages."""

import argparse
import csv
from decimal import Decimal
from fractions import Fraction as Q
import gzip
from hashlib import sha1
from io import StringIO
from itertools import groupby, pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-progress-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-progress-verification.json"
SOURCE = HERE.with_name("hakadi-charge-power-v1") / "source"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0,str(PREVIOUS))
import run_progress as prior
from run_progress import I_SCALE, MS_PER_HOUR, claim, digest, emit, need, read
from run_charge_power import HEADER


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["progress_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified progress study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT/path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected, "confined verified input")
    _,inputs,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same recharge-coordinate study")
    names = ("protocol.json","README.md","run_cycle_origin.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in names}}
    return plan,inputs,read(before),freeze


def records(entry,literal):
    raw = gzip.decompress((SOURCE/(entry["name"]+".gz")).read_bytes())
    need(len(raw) == entry["bytes"] and sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == entry["pin"],
         "same commit-pinned full record")
    stream = StringIO(raw.decode("ascii"))
    if literal:
        reader = csv.DictReader(stream,strict=True)
        need(reader.fieldnames == HEADER,"same source fields")
        values = [(r["step"],r["mode"],int(r["time"]),Q(Decimal(r["current"]))*I_SCALE) for r in reader]
    else:
        reader = csv.reader(stream,strict=True)
        need(next(reader) == HEADER,"same source fields")
        values = [(step,mode,int(t),Q(i)*I_SCALE) for step,mode,t,_,i in reader]
    need(all(i.denominator == 1 for _,_,_,i in values),"source current on native grid")
    return [(step,mode,t,int(i)) for step,mode,t,i in values]


def grouped(rows):
    groups = {}
    offset = 0
    for tag,batch in groupby(rows,key=lambda r:r[:2]):
        count = sum(1 for _ in batch)
        need(tag not in groups,"each archive stage is contiguous")
        groups[tag] = (offset,offset+count)
        offset += count
    return groups


def integrate(rows,bias,bridge_bound,literal):
    quantities = [Q(0),Q(0)] if literal else [0,0]
    times = [0,0]
    edges = []
    for left,right in pairwise(rows):
        left_tag,right_tag = left[:2],right[:2]
        t,i = left[2:]
        u,j = right[2:]
        dt = u-t
        crossing = left_tag != right_tag
        times[crossing] += dt
        if literal:
            quantities[crossing] += Q(i+j,2*I_SCALE)*Q(dt,MS_PER_HOUR)
        else:
            quantities[crossing] += (i+j)*dt
        if crossing:
            edges.append({"from":left_tag,"to":right_tag,"duration_ms":dt})
    if not literal:
        quantities = [Q(q,2*I_SCALE*MS_PER_HOUR) for q in quantities]
    within,bridge = quantities
    signed = within+bridge
    full_bias = bias*sum(times)/MS_PER_HOUR
    internal_bias = bias*times[0]/MS_PER_HOUR
    gap_allowance = bridge_bound*times[1]/MS_PER_HOUR
    return {"start_ms":rows[0][2],"stop_ms":rows[-1][2],"within_stage_ms":times[0],"transition_ms":times[1],
            "within_stage_signed_Ah":within,"nominal_transition_signed_Ah":bridge,"nominal_signed_Ah":signed,
            "linear_bias_enclosure_Ah":[signed-full_bias,signed+full_bias],
            "transition_sensitivity_enclosure_Ah":[within-internal_bias-gap_allowance,within+internal_bias+gap_allowance],
            "transition_edges":edges}


def difference(a,b):
    return [b[0]-a[1],b[1]-a[0]]


def translate(bounds,offset):
    return [q+r for q,r in zip(map(Q,bounds),offset,strict=True)]


def build(plan,inputs,before,marker,literal=False):
    bias = Q(before["current_bias_bound_A"])
    bridge_bound = Q(plan["transition_current_sensitivity_bound_A"])
    tags = {k:tuple(v) for k,v in plan["phase_tags"].items()}
    _,_,entries,_,_ = inputs
    origins = ("discharge","preceding_charge")
    traces = []
    for row in before["archive"]:
        entry = entries[row["trace_index"]]
        need(entry["name"] == row["source_name"] and entry["cell"] == row["cell"] and entry["label_rate_C"] == 2,
             "same post-2C source trace")
        samples = records(entry,literal)
        stages = grouped(samples)
        a,b = stages[tags["discharge"]]
        c,d = stages[tags["recharge"]]
        early,_ = stages[tags["preceding_charge"]]
        need(early < a < b <= c < d and b-a == entry["samples"] and d-c == row["samples"],
             "complete measured charge, discharge and recharge sequence")
        max_gap = max(y[2]-x[2] for x,y in pairwise(samples))
        need(max_gap <= plan["maximum_archive_gap_ms"] and all(x[2] < y[2] for x,y in pairwise(samples)),
             "monotone fully sampled chronology at the declared cadence")
        peak = Q(max(abs(i) for _,_,_,i in samples),I_SCALE)
        need(peak < bridge_bound and all(i < 0 for _,_,_,i in samples[a:b]),"discharge sign and stress magnitude")
        discharge = integrate(samples[a:b],bias,bridge_bound,literal)
        prefix = {role:integrate(samples[start:c+1],bias,bridge_bound,literal)
                  for role,start in zip(origins,(a,early),strict=True)}
        traces.append({"cell":entry["cell"],"source_name":entry["name"],"samples":len(samples),
                       "discharge_samples":b-a,"recharge_samples":d-c,"max_observed_gap_ms":max_gap,
                       "peak_sampled_abs_current_A":peak,"observed_discharge_signed_Ah":discharge["nominal_signed_Ah"],
                       "prefix":prefix})
    need([r["cell"] for r in traces] == [1,2],"paired cell order")
    results = []
    for role in origins:
        a,b = [t["prefix"][role] for t in traces]
        nominal = b["nominal_signed_Ah"]-a["nominal_signed_Ah"]
        linear = difference(a["linear_bias_enclosure_Ah"],b["linear_bias_enclosure_Ah"])
        sensitivity = difference(a["transition_sensitivity_enclosure_Ah"],b["transition_sensitivity_enclosure_Ah"])
        crossings = a["transition_ms"]+b["transition_ms"]
        cases = []
        for case in before["cases"]:
            previous = case["cell_2_minus_cell_1_charge_outer_Ah"]
            full = translate(previous,linear)
            conservative = translate(previous,sensitivity)
            residual = max(Q(0),conservative[0],-conservative[1])
            cases.append({"cap_ticks":case["cap_ticks"],"nominal_translation_outer_Ah":translate(previous,(nominal,nominal)),
                          "linear_bias_outer_Ah":full,"transition_sensitivity_outer_Ah":conservative,
                          "common_origin_excluded_under_transition_sensitivity":not conservative[0] <= 0 <= conservative[1],
                          "additional_transition_duration_at_bound_ms":residual*MS_PER_HOUR/bridge_bound})
        results.append({"origin":role,"nominal_prefix_charge_difference_Ah":nominal,
                        "linear_bias_prefix_difference_Ah":linear,"transition_sensitivity_prefix_difference_Ah":sensitivity,
                        "combined_transition_ms":crossings,
                        "witness_transition_sensitivity_charge_difference_Ah":
                            translate(before["witness_cell_2_minus_cell_1_charge_Ah"],sensitivity),
                        "cases":cases})
    fields = ("charge_window_ms","quarter_ms","voltage_tick_V","current_bias_bound_A","voltage_bias_bound_V",
              "tolerance_A","base_pack_terminal_requirement_W","reserve_W","preceding_discharge_label_C",
              "post_2c_samples","attained_start_radius_ms","count")
    return marker|{k:before[k] for k in fields}|{"transition_current_sensitivity_bound_A":bridge_bound,
                    "traces":traces,"origins":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not OUT.exists(),"fresh cycle-origin study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned cycle-origin method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256,"pinned cycle-origin result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result) == study.read_bytes(),"same earlier-origin bounds")
    if args.action == "audit":
        rows = [c for role in result["origins"] for c in role["cases"]]
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "recorded_samples":sum(t["samples"] for t in result["traces"]),
                                      "origin_cap_cases_checked":len(rows),
                                      "common_origins_excluded":sum(r["common_origin_excluded_under_transition_sensitivity"]
                                                                    for r in rows)}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
