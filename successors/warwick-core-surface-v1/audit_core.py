"""Independent row scan and axis-intercept check for the published raster."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from gzip import open as gzip_open
from itertools import pairwise, product
import json

from run_core import HERE, digest, encode, read, require, verify


def coordinate_scan(pixels,width,panel,plan):
    core, surface = defaultdict(set),defaultdict(set)
    rule=plan["color_rules"]
    radius=plan["horizontal_radius_px"]
    start,stop=plan["cycle_edges_x"][0]-radius,plan["cycle_edges_x"][-1]+radius
    y0,y1=panel["y_scan_inclusive"]
    for y in range(y0,y1+1):
        row=memoryview(pixels)[(width*y+start)*3:(width*y+stop)*3]
        for col,(r,g,b) in enumerate(zip(row[0::3],row[1::3],row[2::3],strict=True),start):
            if r >= g+rule["core"]["min_R_minus_G"] and r >= b+rule["core"]["min_R_minus_B"]:
                core[col].add(y)
            if b >= r+rule["surface"]["min_B_minus_R"] and g >= r+rule["surface"]["min_G_minus_R"] and b >= g+rule["surface"]["min_B_minus_G"]:
                surface[col].add(y)
    return core,surface


def column_value(x,core,surface,panel,plan,threshold,uncertainty):
    radius,pad=plan["horizontal_radius_px"],plan["vertical_padding_px"]
    cols=range(x-radius,x+radius+1)
    if any(i not in core or i not in surface for i in cols):
        return False,None
    core_y=max(y for i in cols for y in core[i])+pad
    surface_y=min(y for i in cols for y in surface[i])-pad
    above,below=[],[]
    classification=[]
    for top,bottom in product(panel["forty_C_y"],panel["twenty_five_C_y"]):
        span=bottom-top
        above.append(Q(25)+15*Q(bottom-core_y,span)-uncertainty)
        below.append(Q(25)+15*Q(bottom-surface_y,span)+uncertainty)
        # Rearrange the axis line inequality without evaluating a temperature.
        classification.append(15*(bottom-core_y) > (threshold+uncertainty-25)*span and
                              15*(bottom-surface_y) < (threshold-uncertainty-25)*span)
    return True,(min(above),max(below)) if all(classification) else None


def check(plan,record,pin):
    with gzip_open(HERE/"figure17.ppm.gz","rb") as f:
        fmt=f.readline().strip()
        width,height=map(int,f.readline().split())
        maxval=int(f.readline())
        data=f.read()
    require(fmt==b"P6" and (width,height)==(1423,897) and maxval==255 and len(data)==width*height*3,
            "validated plot dimensions")
    require(record["study"]==plan["study"] and record["freeze_sha256"]==pin
            and record["threshold_C"]==plan["threshold_C"],"same figure comparison")
    clock=plan["horizontal_reference"]
    tick=Q(clock["span_s"],max(clock["at_250000_s_x"])-min(clock["zero_s_x"]))
    threshold=Q(plan["threshold_C"])
    spans=0
    by_error=defaultdict(list)
    for panel in plan["panels"]:
        core,surface=coordinate_scan(data,width,panel,plan)
        cell=record["cells"][panel["cell"]]
        for err in plan["reading_error_K"]:
            for (a,b),saved in zip(pairwise(plan["cycle_edges_x"]),cell[err],strict=True):
                count=0
                witness=[]
                for x in range(a,b):
                    legible,mark=column_value(x,core,surface,panel,plan,threshold,Q(err))
                    count+=legible
                    if mark is not None:
                        witness.append((x,*mark))
                subsequences=[]
                for row in witness:
                    if not subsequences or row[0]-subsequences[-1][-1][0]>1:
                        subsequences.append([])
                    subsequences[-1].append(row)
                intervals=[]
                for sequence in subsequences:
                    first,last=sequence[0][0],sequence[-1][0]
                    intervals.append({"visible_centers_x":[first,last],"lower_display_span_s":(last-first)*tick,
                                      "minimum_core_lower_C":min(row[1] for row in sequence),
                                      "maximum_surface_upper_C":max(row[2] for row in sequence),
                                      "largest_lower_core_minus_surface_K":max(row[1]-row[2] for row in sequence)})
                observed={"window_x":[a,b],"jointly_legible":count,"witness_columns":len(witness),"intervals":intervals}
                require(json.loads(encode(observed))==saved,"independent axis and color interval readback")
                spans+=len(intervals)
                by_error[err].append(observed)
    for err, rows in by_error.items():
        intervals=[r for a in rows for r in a["intervals"]]
        table={"compared_cell_cycles":len(rows),"cell_cycles_with_witness":sum(bool(a["intervals"]) for a in rows),
               "jointly_legible_columns":sum(a["jointly_legible"] for a in rows),
               "witness_columns":sum(a["witness_columns"] for a in rows),
               "longest_lower_display_span_s":max([r["lower_display_span_s"] for r in intervals] or [Q(0)]),
               "largest_lower_core_minus_surface_K":max([r["largest_lower_core_minus_surface_K"] for r in intervals] or [None])}
        require(json.loads(encode(table))==record["totals"][err],"independent aggregate")
    return {"status":"PASS","compared_cells":len(plan["panels"]),"cycle_error_assessments":sum(map(len,by_error.values())),
            "independent_contiguous_numerical_witnesses":spans}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--freeze-sha256",required=True)
    args=p.parse_args()
    plan=read(HERE/"protocol.json")
    verify(plan,args.freeze_sha256)
    body=HERE/"results/study.json"
    result=check(plan,read(body),args.freeze_sha256)
    print(encode(result | {"study_sha256":digest(body)}).decode(),end="")
