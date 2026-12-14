"""Capture and replay the continuous coupled Hakadi cutoff comparison."""

from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import sys

from sweep import MODES,combine,compact,corner,envelope,prefix_counts,read_flags,shared_verdict,verdict


HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
PARENT=HERE.with_name("hakadi-sodium-voltage-window-v1")
RECEIPT=OWNER/"docs/results/2026/11-28/hakadi-sodium-voltage-window-verification.json"
FREEZE=HERE/"freeze.json"
OUT=HERE/"results"
METHOD=("README.md","protocol.json","sweep.py","run_cutoff.py","audit_cutoff.py","tests/test_sweep.py")

sys.path.insert(0,str(PARENT))
import study as prior
from study import arguments,claim,digest,encoded,load,require


def bind():
    plan=load(HERE/"protocol.json")
    require(digest(RECEIPT)==plan["parent_receipt_sha256"],"pinned discrete voltage-window receipt")
    receipt=load(RECEIPT)
    require(receipt["status"]=="PASS" and all(digest(OWNER/path)==pin for path,pin in receipt["files_sha256"].items()),
            "same audited voltage-window source")
    source,roles,frozen=prior.bind()
    parent=PARENT.relative_to(OWNER).as_posix()
    previous=prior.recorded(prior.admit(frozen,receipt["files_sha256"][f"{parent}/freeze.json"]),
                            receipt["files_sha256"][f"{parent}/results/study.json"])
    require(Q(plan["offset_radius_ticks"],plan["native_voltage_ticks_per_V"])==Q(source["threshold_sensitivity_V"]) and
            plan["directed_inversion_bits"]==source["charge_inversion_bits"] and
            plan["native_voltage_ticks_per_V"]==10000,"same native ticks and inherited sample sensitivity")
    method={"study":plan["study"],"parent_receipt_sha256":plan["parent_receipt_sha256"],
            "projection_sha256":digest(prior.DATA),"files_sha256":{p:digest(HERE/p) for p in METHOD}}
    return plan,source,roles,previous,method


def admission(freeze,pin):
    require(digest(FREEZE)==pin and load(FREEZE)==freeze,"externally pinned coupled cutoff method")
    return {"study":freeze["study"],"freeze_sha256":pin,"exclusive_first_capture":True}


def saved(marker,pin):
    path=OUT/"study.json"
    require(digest(path)==pin and load(OUT/"first-attempt.json")==marker,"externally pinned coupled cutoff capture")
    return load(path)


def contacts(traces,lo,hi,unit):
    indices=[[trace.endpoint(tick*unit) for tick in range(lo,hi+1)] for trace in traces]
    require(all(j is not None for row in indices for j in row),"every displaced cutoff lies on the admitted traces")
    windows=[]
    for trace,row in zip(traces,indices,strict=True):
        observed=[v//unit for _,v,_ in trace.points[:row[0]+1]]
        windows.append([min(observed),max(observed)])
    require(all(2*a[0]>b[1] for a,b in (windows,windows[::-1])),
            "strict work-margin monotonicity for both matched-charge branches")
    return indices,windows


def compare(traces,plan):
    start,stop=plan["nominal_cutoff_ticks"]
    radius=plan["offset_radius_ticks"]
    unit=prior.SCALE//plan["native_voltage_ticks_per_V"]
    (a,b),volts=contacts(traces,start-radius,stop+radius,unit)
    bits=plan["directed_inversion_bits"]

    @cache
    def work_at(branch,charge):
        return traces[branch].at_charge(charge,bits)

    @cache
    def paired(i,j):
        return corner(traces[0].prefix_at,traces[1].prefix_at,i,j,work_at)

    def independent(left,right):
        return combine(paired(max(0,a[right]-1),b[left]),paired(a[left],max(0,b[right]-1)))

    local=[independent(i,i) for i in range(len(a))]
    prefix=prefix_counts(local)
    states={mode:[] for mode in MODES}
    checkpoints=[]
    named=set(plan["checkpoints_ticks"])
    for tick in range(start,stop+1):
        left=tick-start
        right=left+2*radius
        once=independent(left,right)
        states["independent"].append(verdict(read_flags(once)))
        states["shared"].append(shared_verdict(prefix,left,right+1))
        if tick in named:
            checkpoints.append({"tick":tick,"independent":envelope([once]),"shared":envelope(local[left:right+1])})
    result={"prefix_voltage_ranges_ticks":volts,"checkpoints":checkpoints,
            "modes":{mode:compact(start,series) for mode,series in states.items()}}
    return result,states


def joint(start,all_states):
    result={}
    for mode in MODES:
        combined=[]
        for first,second in zip(*(row[mode] for row in all_states),strict=True):
            label=first[0] if first[0]==second[0] and first[0] in ("CHARGE_REACH","VOLTAGE") else "UNRESOLVED"
            combined.append((label,first[1] and second[1]))
        result[mode]=compact(start,combined)
    return result


def compute(plan,source,roles,previous,marker):
    samples=prior.points(source,roles)
    s=prior.SCALE
    traces={(r["cell"],r["label_rate_C"]):prior.reconstruct([(t*(s//1000),v*(s//10000),i*(s//10000))
            for t,v,i in samples[r["name"]]]) for r in roles}
    cells=[]
    all_states=[]
    for specimen in source["cell_ids"]:
        result,states=compare(tuple(traces[specimen,rate] for rate in source["label_rates_C"]),plan)
        earlier=next(row for row in previous["pairs"] if row["cell"]==specimen and row["cutoff_V"]=="3")
        cells.append({"cell":specimen,
                      "parent_marginal_charge_dominance_at_3V":earlier["sensitivity"]["charge_dominance_certified"],
                      **result})
        all_states.append(states)
    return {"status":"PASS",**marker,"cells":cells,"same_guarantee_on_both_specimens":joint(plan["nominal_cutoff_ticks"][0],all_states)}


def main():
    args=arguments()
    plan,source,roles,old,freeze=bind()
    if args.action=="seal":
        require(not OUT.exists(),"fresh coupled cutoff version")
        claim(FREEZE,freeze)
        print(digest(FREEZE))
        return
    marker=admission(freeze,args.freeze_sha256)
    if args.action=="capture":
        OUT.mkdir()
        claim(OUT/"first-attempt.json",marker)
        claim(OUT/"study.json",compute(plan,source,roles,old,marker))
    else:
        first=saved(marker,args.study_sha256)
        require(encoded(first)==encoded(compute(plan,source,roles,old,marker)),"byte-identical coupled cutoff replay")
    print(digest(OUT/"study.json"))


if __name__=="__main__":
    main()
