"""Capture and replay the exact differential cutoff boundary."""

from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import sys


HERE=Path(__file__).resolve().parent
COUPLED=HERE.with_name("hakadi-sodium-coupled-cutoff-v1")
OUT=HERE/"results"
FREEZE=HERE/"freeze.json"
METHOD=("README.md","protocol.json","run_skew.py","audit_skew.py","tests/test_skew.py")

sys.path.insert(0,str(COUPLED))
import run_cutoff as previous
from run_cutoff import arguments,claim,digest,encoded,load,prior,require
from sweep import corner


def bind():
    protocol=load(HERE/"protocol.json")
    coupling,source,roles,old,freeze=previous.bind()
    marker=previous.admission(freeze,protocol["parent_freeze_sha256"])
    parent=previous.saved(marker,protocol["parent_study_sha256"])
    audit_path=COUPLED/"results/audit.json"
    require(digest(audit_path)==protocol["parent_audit_sha256"] and load(audit_path)["status"]=="PASS" and
            load(audit_path)["study_sha256"]==protocol["parent_study_sha256"],"pinned coupled result and independent audit")
    require(protocol["nominal_ticks"]==coupling["checkpoints_ticks"],"same voltage checkpoints as coupled result")
    trace={"study":protocol["study"],"parent_study_sha256":protocol["parent_study_sha256"],
           "parent_audit_sha256":protocol["parent_audit_sha256"],"files_sha256":{p:digest(HERE/p) for p in METHOD}}
    return protocol,coupling,source,roles,parent,trace


def last_failure(lo,hi,x,nonpositive):
    if not nonpositive(x,lo):
        return None
    if nonpositive(x,hi):
        return hi
    a,b=lo,hi
    while b-a>1:
        mid=(a+b)//2
        if nonpositive(x,mid):
            a=mid
        else:
            b=mid
    return a


def first_skew(lo,hi,nonpositive):
    options=[]
    for x in range(lo,hi+1):
        bad=last_failure(lo,hi,x,nonpositive)
        if bad is None:
            continue
        end=min(hi,bad+1)
        attained=x<end or bad==hi
        options.append((max(0,x-end),not attained,x,end))
    if not options:
        return None,False,None
    skew,opened,x,end=min(options)
    y=min(x,end) if not opened else Q(end)-Q(1,2)
    return skew,not opened,[Q(x),Q(y)]


def compute(protocol,coupled,source,roles,parent,marker):
    data=prior.points(source,roles)
    factor=prior.SCALE
    traces={(r["cell"],r["label_rate_C"]):prior.reconstruct([
            (t*(factor//1000),v*(factor//10000),i*(factor//10000)) for t,v,i in data[r["name"]]]) for r in roles}
    step=factor//10000
    spread=coupled["offset_radius_ticks"]
    cases=[]
    for c in parent["cells"]:
        specimen=c["cell"]
        a,b=(traces[specimen,rate] for rate in source["label_rates_C"])

        @cache
        def work(branch,charge):
            return (a,b)[branch].at_charge(charge,coupled["directed_inversion_bits"])

        @cache
        def paired(i,j):
            return corner(a.prefix_at,b.prefix_at,i,j,work)

        @cache
        def first(branch,tick):
            return (a,b)[branch].endpoint(Q(tick)*step)

        def margin(x,y):
            return paired(max(0,first(0,x)-1),first(1,y))

        def nonpositive(x,y):
            _,(lo,hi)=margin(x,y)
            require(hi<=0 or lo>0,"directed arithmetic defines the exact sign")
            return hi<=0

        for tick in protocol["nominal_ticks"]:
            skew,attained,witness=first_skew(tick-spread,tick+spread,nonpositive)
            found=None
            if witness:
                x,y=witness
                loss,bound=margin(x,y)
                require(loss>0 and bound[1]<=0,"witnessed loss-order failure")
                found={"effective_cutoffs_ticks":witness,"absolute_difference_ticks":abs(x-y),
                       "margin_Wh":bound,"total_loss_Wh":loss}
            cases.append({"cell":specimen,"nominal_ticks":tick,"failure_infimum_ticks":skew,
                          "failure_at_infimum":attained,"witness":found})
    return {"status":"PASS",**marker,"cases":cases}


def launch(freeze,pin):
    require(digest(FREEZE)==pin and load(FREEZE)==freeze,"externally pinned differential cutoff method")
    return {"study":freeze["study"],"freeze_sha256":pin,"exclusive_first_capture":True}


def recorded(marker,pin):
    path=OUT/"study.json"
    require(digest(path)==pin and load(OUT/"first-attempt.json")==marker,"externally pinned cutoff skew result")
    return load(path)


if __name__=="__main__":
    args=arguments()
    protocol,coupled,source,roles,parent,freeze=bind()
    if args.action=="seal":
        require(not OUT.exists(),"fresh cutoff-skew follow-up")
        claim(FREEZE,freeze)
        print(digest(FREEZE))
    else:
        marker=launch(freeze,args.freeze_sha256)
        if args.action=="capture":
            OUT.mkdir()
            claim(OUT/"first-attempt.json",marker)
            claim(OUT/"study.json",compute(protocol,coupled,source,roles,parent,marker))
        else:
            result=recorded(marker,args.study_sha256)
            require(encoded(result)==encoded(compute(protocol,coupled,source,roles,parent,marker)),
                    "byte-identical exact differential cutoff replay")
        print(digest(OUT/"study.json"))
