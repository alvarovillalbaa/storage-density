"""Compare all distinguishable thresholds in the original digitization."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise, product
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from run_core import bitmap,digest,encode,read,require,save,verify
from figure import color_columns,overlap_envelopes
from audit_core import coordinate_scan,column_value

METHOD=("README.md","protocol.json","analyze.py","test_thresholds.py")


def open_union(intervals):
    merged=[]
    for lo,hi in sorted(intervals):
        if lo >= hi:
            continue
        if merged and lo < merged[-1][1]:
            merged[-1]=merged[-1][0],max(hi,merged[-1][1])
        else:
            merged.append((lo,hi))
    return merged


def compute(base, plan, parent_result, pin):
    width,raster=bitmap()
    cells={}
    for panel in base["panels"]:
        cell=panel["cell"]
        points=overlap_envelopes(color_columns(raster,width,panel,base),panel,base)
        cells[cell]={}
        for uncertainty in base["reading_error_K"]:
            e=Q(uncertainty)
            limits={x:(value["surface"][1]+e,value["core"][0]-e) for x,value in points.items()}
            cells[cell][uncertainty]=[open_union(limits[x] for x in range(a,b) if x in limits)
                                      for a,b in pairwise(base["cycle_edges_x"])]
    result={}
    for err in base["reading_error_K"]:
        groups=[r for values in cells.values() for r in values[err]]
        anchors={str(t):sum(any(lo < t < hi for lo,hi in region) for region in groups)
                 for t in plan["display_anchors_C"]}
        require(anchors["30"]==parent_result["totals"][err]["cell_cycles_with_witness"],"same original 30 C result")
        result[err]=anchors
    return {"study":plan["study"],"freeze_sha256":pin,"cycle_open_threshold_intervals_C":cells,
            "witness_cycles_at_threshold_C":result}


def audit(base, plan, saved):
    width,raster=bitmap()
    labels=plan["display_anchors_C"]
    total={err:{str(t):0 for t in labels} for err in base["reading_error_K"]}
    widest={err:Q(0) for err in base["reading_error_K"]}
    assessed=0
    for panel in base["panels"]:
        core,surface=coordinate_scan(raster,width,panel,base)
        radius,pad=base["horizontal_radius_px"],base["vertical_padding_px"]

        def readback(x,e):
            around=range(x-radius,x+radius+1)
            if any(y not in core or y not in surface for y in around):
                return None
            bot=max(max(core[y]) for y in around)+pad
            top=min(min(surface[y]) for y in around)-pad
            axes=list(product(panel["forty_C_y"],panel["twenty_five_C_y"]))
            lo=max(25+15*Q(b-top,b-a) for a,b in axes)+e
            hi=min(25+15*Q(b-bot,b-a) for a,b in axes)-e
            return (lo,hi) if lo < hi else None

        cycles=saved["cycle_open_threshold_intervals_C"][panel["cell"]]
        for err in base["reading_error_K"]:
            e=Q(err)
            for (a,b),reported in zip(pairwise(base["cycle_edges_x"]),cycles[err],strict=True):
                inputs=[up for x in range(a,b) if (up:=readback(x,e)) is not None]
                recovered=[(Q(lo),Q(hi)) for lo,hi in reported]
                require(all(lo < hi for lo,hi in recovered) and all(x[1] <= y[0] for x,y in pairwise(recovered)),
                        "canonical disjoint open intervals")
                endpoints=sorted({t for pair in inputs+recovered for t in pair})
                check=endpoints+[(x+y)/2 for x,y in pairwise(endpoints)]
                require(all(any(lo < t < hi for lo,hi in inputs)==any(lo < t < hi for lo,hi in recovered)
                            for t in check),"threshold union at every endpoint and interior component")
                widest[err]=max(widest[err],max((hi-lo for lo,hi in inputs),default=Q(0)))
                for t in labels:
                    measured=any(column_value(x,core,surface,panel,base,Q(t),e)[1] is not None for x in range(a,b))
                    total[err][str(t)]+=measured
                assessed+=1
    require(saved["witness_cycles_at_threshold_C"]==total,"same independent anchor counts")
    return {"status":"PASS","cell_cycle_error_roles":assessed,
            "largest_lower_core_minus_surface_K_at_one_column":widest}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("seal","capture","replay","audit"))
    parser.add_argument("--freeze-sha256")
    args=parser.parse_args()
    plan=read(HERE/"protocol.json")
    base=read(HERE.parent/"protocol.json")
    verify(base,plan["base_freeze_sha256"])
    p=HERE.parent/"results/study.json"
    require(digest(p)==plan["base_result_sha256"],"unchanged primary result")
    meta={"study":plan["study"],"before_first_threshold_spectrum":True,
          "files_sha256":{f:digest(HERE/f) for f in METHOD}}
    path=HERE/"freeze.json"
    if args.action=="seal":
        save(path,meta)
        print(digest(path))
        return
    pin=args.freeze_sha256
    require(digest(path)==pin and read(path)==meta,"pinned threshold method")
    folder=HERE/"results"
    first={"exclusive":True,"freeze_sha256":pin}
    if args.action=="capture":
        folder.mkdir()
        save(folder/"first-attempt.json",first)
        save(folder/"study.json",compute(base,plan,read(p),pin))
    else:
        require(read(folder/"first-attempt.json")==first,"unchanged first attempt")
        if args.action=="audit":
            saved=read(folder/"study.json")
            require(saved["study"]==plan["study"] and saved["freeze_sha256"]==pin,"same threshold spectrum")
            print(encode(audit(base,plan,saved)).decode(),end="")
            return
        require((folder/"study.json").read_bytes()==encode(compute(base,plan,read(p),pin)),"exact threshold replay")
    print(digest(folder/"study.json"))


if __name__=="__main__":
    main()
