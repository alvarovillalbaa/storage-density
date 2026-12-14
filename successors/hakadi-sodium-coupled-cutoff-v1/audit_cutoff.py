"""Independently reintegrate the traces and check every cutoff interval."""

from collections import Counter,defaultdict
import csv
from fractions import Fraction as Q
from functools import cache
import gzip
from itertools import pairwise
import sys

from run_cutoff import admission,arguments,bind,encoded,prior,require,saved
from audit import Slice


def read_samples(manifest,source):
    rows=defaultdict(list)
    with gzip.open(prior.DATA,"rt",encoding="ascii",newline="") as stream:
        reader=csv.DictReader(stream,strict=True)
        require(reader.fieldnames==["source","time_ms","voltage_100uV","discharge_100uA"],
                "raw source columns")
        for row in reader:
            rows[row["source"]].append(tuple(int(row[k]) for k in ("time_ms","voltage_100uV","discharge_100uA")))
    require(set(rows)=={r["name"] for r in manifest},"same literal source roles")
    for role in manifest:
        points=rows[role["name"]]
        require(len(points)==role["samples"] and all(v>0 and i>0 for _,v,i in points) and
                all(0<b[0]-a[0]<=source["maximum_sample_gap_ms"] for a,b in pairwise(points)),
                "separately checked chronological raw samples")
    return rows


def first_hits(samples,lo,hi):
    """Fill the thresholds admitted at their chronologically earliest sample."""
    result=[None]*(hi-lo+1)
    remaining=hi
    for index,(_,v,_) in enumerate(samples):
        if v>remaining:
            continue
        bottom=max(lo,v)
        for level in range(bottom,remaining+1):
            result[level-lo]=index
        remaining=bottom-1
        if remaining<lo:
            break
    require(remaining<lo,"all cutoffs have a literal first-stop index")
    return result


def independent_pair(traces,plan,record,count):
    start,stop=plan["nominal_cutoff_ticks"]
    spread=plan["offset_radius_ticks"]
    limits=(start-spread,stop+spread)
    a,b=[first_hits(trace.samples,*limits) for trace in traces]
    ranges=[]
    for trace,index in zip(traces,(a[0],b[0]),strict=True):
        observed=[v for _,v,_ in trace.samples[:index+1]]
        ranges.append([min(observed),max(observed)])
    require(ranges==record["prefix_voltage_ranges_ticks"] and
            2*ranges[0][0]>ranges[1][1] and 2*ranges[1][0]>ranges[0][1],
            "independently proved all coupled derivatives have the required sign")

    @cache
    def work(branch,charge):
        count["independent_charge_queries"] += 1
        return traces[branch].at_charge(charge)

    @cache
    def at(i,j):
        qa,ea=traces[0].prefix(i)
        qb,eb=traces[1].prefix(j)
        common=min(qa,qb)
        x,y=work(0,common)
        z,w=work(1,common)
        difference=ea-eb
        return difference,difference-2*(y-z),difference-2*(x-w)

    @cache
    def edges(left_a,right_a,left_b,right_b):
        return at(left_a,right_b),at(right_a,left_b)

    def masks(pair):
        lo,hi=pair
        return ((lo[0]>0)+2*(lo[1]>0)+4*(hi[2]<0)+8*(lo[2]<0)+16*(hi[1]>0))

    def label(all_mask,any_mask):
        if all_mask&2:
            text="CHARGE_REACH"
        elif all_mask&4:
            text="VOLTAGE"
        elif any_mask&24==24:
            text="BOTH_ORDERS"
        else:
            text="UNRESOLVED"
        return text,bool(all_mask&1)

    local=[edges(max(0,i-1),i,max(0,j-1),j) for i,j in zip(a,b,strict=True)]
    flags=list(map(masks,local))
    certified={}
    named={row["tick"]:row for row in record["checkpoints"]}
    require(list(named)==plan["checkpoints_ticks"],"same named checkpoints")
    for tick in range(start,stop+1):
        lo,hi=tick-start,tick-start+2*spread
        whole=edges(max(0,a[hi]-1),a[lo],max(0,b[hi]-1),b[lo])
        direct=masks(whole)
        all_mask,any_mask=31,0
        for option in set(flags[lo:hi+1]):
            all_mask &= option
            any_mask |= option
        certified[tick]={"independent":label(direct,direct),"shared":label(all_mask,any_mask)}
        if tick in named:
            for mode,group in (("independent",[whole]),("shared",local[lo:hi+1])):
                view=named[tick][mode]
                low,high=zip(*group,strict=True)
                require(list(map(Q,view["total_loss_Wh"]))==[min(v[0] for v in low),max(v[0] for v in high)],
                        "independent actual minimum and maximum total loss")
                for name,interval in (("minimum_dominance_Wh",[min(v[1] for v in low),min(v[2] for v in low)]),
                                      ("maximum_dominance_Wh",[max(v[1] for v in high),max(v[2] for v in high)])):
                    outer_l,outer_h=map(Q,view[name])
                    require(outer_l<=interval[0]<=interval[1]<=outer_h,
                            "tighter independent quadrature lies within stored corner enclosure")
                count["checkpoint_extrema_checked"] += 1
    require(len(local)==limits[1]-limits[0]+1,"complete displaced threshold grid")
    count["common_effective_threshold_cells_checked"] += len(local)
    return certified


def verify_band(table,domain,expected,count):
    start,stop=domain
    totals=Counter()
    point=start
    previous=None
    for lo,hi,label,flag in table["left_closed_right_open"]:
        require(lo==point<hi<=stop and (label,flag)!=previous,"complete compact intervals")
        for tick in range(lo,hi):
            rel,positive=expected(tick)
            require(flag==positive and (label=="UNRESOLVED" or label==rel),"independent global verdict across the tick interval")
            count["continuous_atomic_interval_checks"] += 1
        point=hi
        previous=(label,flag)
        totals[label] += hi-lo
        totals["POSITIVE_TOTAL_LOSS"] += (hi-lo)*flag
    actual_loss,flag=table["upper_endpoint"]
    ref,positive=expected(stop)
    require(point==stop and flag==positive and (actual_loss=="UNRESOLVED" or actual_loss==ref) and
            all(totals[k]==v for k,v in table["tick_counts"].items()),"right endpoint and summed band widths")
    count["top_endpoint_checks"] += 1


def check(plan,source,roles,old,record):
    data=read_samples(roles,source)
    traces={(role["cell"],role["label_rate_C"]):Slice(data[role["name"]]) for role in roles}
    count=Counter(source_samples=sum(map(len,data.values())),source_traces=len(data))
    all_cells=[]
    for cell,saved_cell in zip(source["cell_ids"],record["cells"],strict=True):
        previous=next(r for r in old["pairs"] if r["cell"]==cell and r["cutoff_V"]=="3")
        require(saved_cell["cell"]==cell and bool(saved_cell["parent_marginal_charge_dominance_at_3V"])==
                previous["sensitivity"]["charge_dominance_certified"],"original comparison readback")
        states=independent_pair(tuple(traces[cell,r] for r in source["label_rates_C"]),plan,saved_cell,count)
        all_cells.append(states)
        for mode,band in saved_cell["modes"].items():
            verify_band(band,plan["nominal_cutoff_ticks"],lambda t:states[t][mode],count)
    for mode,band in record["same_guarantee_on_both_specimens"].items():
        def combined(tick):
            one,two=(cell[tick][mode] for cell in all_cells)
            return (one[0] if one[0]==two[0] and one[0] in ("CHARGE_REACH","VOLTAGE") else "UNRESOLVED",
                    one[1] and two[1])
        verify_band(band,plan["nominal_cutoff_ticks"],combined,count)
    return {"status":"PASS",**count}


if __name__=="__main__":
    args=arguments(False)
    plan,source,roles,old,freeze=bind()
    marker=admission(freeze,args.freeze_sha256)
    captured=saved(marker,args.study_sha256)
    require(captured["status"]=="PASS" and all(captured[k]==v for k,v in marker.items()),
            "same first coupled cutoff capture")
    sys.stdout.buffer.write(encoded(check(plan,source,roles,old,captured)|{"study_sha256":args.study_sha256}))
