"""Freeze and replay the Figure 17 paired threshold comparison."""

import argparse
from fractions import Fraction as Q
from gzip import decompress
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path

from figure import assess, color_columns, overlap_envelopes


HERE = Path(__file__).resolve().parent
METHOD = ("README.md","protocol.json","source.json","figure17.ppm.gz","figure.py",
          "run_core.py","audit_core.py","tests/test_figure.py")


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def encode(body):
    return (json.dumps(body,sort_keys=True,separators=(",",":"),default=str,allow_nan=False)+"\n").encode()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def manifest(plan):
    return {"study":plan["study"],"before_first_paired_threshold_score":True,
            "files_sha256":{n:digest(HERE/n) for n in METHOD}}


def verify(plan,pin):
    p = HERE/"freeze.json"
    require(digest(p)==pin and read(p)==manifest(plan),"external pin and exact method")


def bitmap():
    source = read(HERE/"source.json")["figure_source"]
    raw = decompress((HERE/"figure17.ppm.gz").read_bytes())
    fmt,size,channels,payload = raw.split(b"\n",3)
    width,height = map(int,size.split())
    require(fmt==b"P6" and channels==b"255" and [width,height]==source["dimensions_px"]
            and len(payload)==3*width*height and sha256(raw).hexdigest()==source["decoded_rgb_sha256"],
            "exact figure bitmap and dimensions")
    return width,payload


def solve(plan,pin):
    width,raster = bitmap()
    reference = plan["horizontal_reference"]
    unit = Q(reference["span_s"],reference["at_250000_s_x"][1]-reference["zero_s_x"][0])
    threshold = Q(plan["threshold_C"])
    edges = plan["cycle_edges_x"]
    cells = {}
    for panel in plan["panels"]:
        tonal = color_columns(raster,width,panel,plan)
        windows = overlap_envelopes(tonal,panel,plan)
        cells[panel["cell"]] = {err:[assess(windows,a,b,threshold,Q(err),unit) for a,b in pairwise(edges)]
                                for err in plan["reading_error_K"]}
    totals = {}
    for err in plan["reading_error_K"]:
        sampled = [row for cell in cells.values() for row in cell[err]]
        intervals = [span for row in sampled for span in row["intervals"]]
        totals[err] = {"compared_cell_cycles":len(sampled),"cell_cycles_with_witness":sum(bool(row["intervals"]) for row in sampled),
                       "jointly_legible_columns":sum(row["jointly_legible"] for row in sampled),
                       "witness_columns":sum(row["witness_columns"] for row in sampled),
                       "longest_lower_display_span_s":max((row["lower_display_span_s"] for row in intervals),default=Q(0)),
                       "largest_lower_core_minus_surface_K":max((row["largest_lower_core_minus_surface_K"] for row in intervals),default=None)}
    return {"study":plan["study"],"freeze_sha256":pin,"threshold_C":plan["threshold_C"],"cells":cells,"totals":totals}


def save(p,body):
    with p.open("xb") as file:
        file.write(encode(body))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("seal","capture","replay"))
    parser.add_argument("--freeze-sha256")
    args=parser.parse_args()
    plan=read(HERE/"protocol.json")
    folder=HERE/"results"
    if args.action=="seal":
        require(not folder.exists(),"study version not attempted")
        bitmap()
        save(HERE/"freeze.json",manifest(plan))
        print(digest(HERE/"freeze.json"))
        return
    pin=args.freeze_sha256
    verify(plan,pin)
    first={"study":plan["study"],"exclusive":True,"freeze_sha256":pin}
    marker,body=folder/"first-attempt.json",folder/"study.json"
    if args.action=="capture":
        folder.mkdir()
        save(marker,first)
        save(body,solve(plan,pin))
    else:
        require(marker.read_bytes()==encode(first),"same exclusive first attempt")
        require(body.read_bytes()==encode(solve(plan,pin)),"exact replay")
    print(digest(body))


if __name__=="__main__":
    main()
