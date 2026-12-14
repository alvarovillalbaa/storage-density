"""Audit the exact skew boundary by searching the opposite coordinate."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
import sys

from run_skew import arguments,bind,encoded,launch,recorded,require
from audit_cutoff import Slice,first_hits,read_samples


def first_bad_x(lo,hi,y,bad):
    if not bad(hi,y):
        return None
    left,right=lo,hi
    while left<right:
        mid=(left+right)//2
        if bad(mid,y):
            right=mid
        else:
            left=mid+1
    return left


def independent(probes,plan,source,traces):
    counter=Counter()
    spread=plan["offset_radius_ticks"]
    for (cell,t),item in zip(product(source["cell_ids"],plan["checkpoints_ticks"]),probes,strict=True):
        require((item["cell"],item["nominal_ticks"])==(cell,t),"same registered cutoff and source pairing")
        left,right=(traces[cell,rate] for rate in source["label_rates_C"])
        lo,hi=t-spread,t+spread
        left_hits,right_hits=(first_hits(trace.samples,lo,hi) for trace in (left,right))

        @cache
        def work(which,q):
            return (left,right)[which].at_charge(q)

        @cache
        def margin(i,j):
            a,x=left.prefix(i)
            b,y=right.prefix(j)
            low,high=work(0,min(a,b))
            low_b,high_b=work(1,min(a,b))
            loss=x-y
            return loss,(loss-2*(high-low_b),loss-2*(low-high_b))

        def nonpositive(x,y):
            _,(low,high)=margin(max(0,left_hits[x-lo]-1),right_hits[y-lo])
            require(low>0 or high<=0,"independent directed sign resolves search")
            return high<=0

        options=[]
        for y in range(lo,hi+1):
            x=first_bad_x(lo,hi,y,nonpositive)
            if x is None:
                continue
            boundary=min(hi,y+1)
            options.append((max(0,x-boundary),not (x<boundary or y==hi)))
        val,opened=min(options) if options else (None,True)
        require((val,not opened)==(item["failure_infimum_ticks"],item["failure_at_infimum"]),
                "opposite search verifies exact boundary and openness")
        witness=item["witness"]
        require(bool(options)==(witness is not None),"witness iff failure is possible")
        if witness:
            x,y=map(Q,witness["effective_cutoffs_ticks"])
            amount=abs(x-y)
            require(lo<=x<=hi and lo<=y<=hi and amount==Q(witness["absolute_difference_ticks"]) and
                    amount==(val+Q(1,2) if opened else val),"admissible exact witness distance")
            i=left.index(x/10000)
            j=right.index(y/10000)
            loss,(small,big)=margin(max(0,i-1),j)
            a,b=map(Q,witness["margin_Wh"])
            require(loss==Q(witness["total_loss_Wh"])>0 and a<=small<=big<=b<=0,
                    "independently reintegrated the failing witness")
            counter["failure_witnesses_checked"]+=1
        counter["skew_boundaries_checked"]+=1
        counter["effective_high_current_positions_checked"]+=hi-lo+1
    return {"status":"PASS",**counter}


if __name__=="__main__":
    args=arguments(False)
    protocol,coupling,source,roles,parent,freeze=bind()
    marker=launch(freeze,args.freeze_sha256)
    data=read_samples(roles,source)
    result=recorded(marker,args.study_sha256)
    require(result["status"]=="PASS" and all(result[k]==v for k,v in marker.items()) and
            [r["cell"] for r in parent["cells"]]==source["cell_ids"] and
            protocol["nominal_ticks"]==coupling["checkpoints_ticks"],"same skew capture and audited domain")
    traces={(r["cell"],r["label_rate_C"]):Slice(data[r["name"]]) for r in roles}
    report=independent(result["cases"],coupling,source,traces)
    sys.stdout.buffer.write(encoded(report|{"study_sha256":args.study_sha256}))
