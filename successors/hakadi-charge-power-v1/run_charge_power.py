"""Integrate the four archived recharge phases and enclose charge power."""

import argparse
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha1,sha256
from io import StringIO
from itertools import pairwise
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = HERE.with_name("hakadi-sodium-voltage-window-v1")/"source.json"
OUT = HERE/"results"
FREEZE = HERE/"freeze.json"
POWER_TICKS = 100_000_000
MS_PER_HOUR = 3_600_000
HEADER = ["step","mode","time","voltage","current"]


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def emit(value):
    return (json.dumps(value,default=str,sort_keys=True,separators=(",",":"))+"\n").encode()


def claim(path, value):
    with path.open("xb") as f:
        f.write(emit(value))


def bind():
    plan = read(HERE/"protocol.json")
    need(digest(SOURCE) == plan["source_manifest_sha256"], "pinned set of four original Git blobs")
    rows = read(SOURCE)["rows"]
    names = ("protocol.json","README.md","run_charge_power.py","audit_charge_power.py","verify_export.py")
    raw = [f"source/{r['name']}.gz" for r in rows]
    method = {"study": plan["study"], "source_sha256": {str(SOURCE.relative_to(OWNER)):digest(SOURCE)},
              "files_sha256": {name:digest(HERE/name) for name in (*names,*raw)}}
    return plan,rows,method


def phase(entry, plan):
    blob = gzip.decompress((HERE/"source"/(entry["name"]+".gz")).read_bytes())
    body = f"blob {len(blob)}\0".encode()+blob
    need(len(blob) == entry["bytes"] and sha1(body).hexdigest() == entry["pin"], "same original git blob")
    reader = csv.reader(StringIO(blob.decode("ascii")),strict=True)
    need(next(reader) == HEADER, "literal source fields")
    addresses = []
    points = []
    for row,(step,mode,ms,v,i) in enumerate(reader,2):
        if (step,mode) == (plan["selection"]["step"],plan["selection"]["mode"]):
            a,b = Q(v)*10000,Q(i)*10000
            need(a.denominator == b.denominator == 1 and a > 0, "exact signed source ticks")
            points.append((int(ms),int(a),int(b)))
            addresses.append(row)
    need(len(points) >= 2 and len(points) == addresses[-1]-addresses[0]+1, "single uninterrupted recharge stage")
    return points,addresses[0],addresses[-1]


def integrate(points, window, max_gap):
    times = [t for t,_,_ in points]
    data = []
    prefix = [0]
    charge_twice = 0
    low,high = min(v*i for _,v,i in points),max(v*i for _,v,i in points)
    for (t,v,i),(u,w,j) in pairwise(points):
        dt = u-t
        need(0 < dt <= max_gap, "strict native time without unsupported gaps")
        bv,bi = w-v,j-i
        x,y,z = v*i,v*bi+i*bv,bv*bi
        data.append((dt,x,y,z))
        prefix.append(prefix[-1]+dt*(6*x+3*y+2*z))
        charge_twice += (i+j)*dt
        if z and 0 < (s := Q(-y,2*z)) < 1:
            p = x+s*(y+s*z)
            low,high = min(low,p),max(high,p)

    def area(t, j):
        if t == times[j]:
            return prefix[j]
        d,x,y,z = data[j]
        h = t-times[j]
        return prefix[j]+Q(h*(6*d*d*x+h*(3*d*y+2*z*h)),d*d)

    final = times[-1]-window
    need(final >= times[0], "complete rolling interval exists")
    starts = sorted({t for t in times if t <= final}|{final})
    left = right = 0
    best = None
    for s in starts:
        while times[left+1] <= s:
            left += 1
        while right+1 < len(times) and times[right+1] <= s+window:
            right += 1
        score = Q(area(s+window,right)-area(s,left),6*window)
        best = max((score,-s),best) if best is not None else (score,-s)
    mean, stamp = best
    grid_gap = max((b-a for a,b in pairwise(starts)),default=0)
    upper = min(high,mean+Q((high-low)*grid_gap,2*window))
    return {"samples":len(points),"observed_ms":[times[0],times[-1]],
            "signed_input_Ah":Q(charge_twice,2*10000*MS_PER_HOUR),
            "signed_input_Wh":Q(prefix[-1],6*POWER_TICKS*MS_PER_HOUR),
            "pointwise_power_W":[Q(low,POWER_TICKS),Q(high,POWER_TICKS)],
            "window_starts_checked":len(starts),"best_window_start_ms":-stamp,"start_grid_max_gap_ms":grid_gap,
            "maximum_10s_charge_power_W":[Q(mean,POWER_TICKS),Q(upper,POWER_TICKS)]}


def aggregate(cards):
    first,second = sorted({p["cell"] for p in cards})
    instant = sum(max(Q(p["pointwise_power_W"][1]) for p in cards if p["cell"] == cell) for cell in (first,second))
    mean = sum(max(Q(p["maximum_10s_charge_power_W"][1]) for p in cards if p["cell"] == cell) for cell in (first,second))
    return {"cells":[first,second],"instantaneous_terminal_upper_W":instant,"ten_second_terminal_upper_W":mean}


def evaluate(plan, rows, marker):
    result = []
    for entry in rows:
        points,i,j = phase(entry,plan)
        result.append({"file":entry["name"],"cell":entry["cell"],"previous_discharge_label_C":entry["label_rate_C"],
                       "csv_rows_inclusive":[i,j]} | integrate(points,plan["window_ms"],plan["maximum_observed_gap_ms"]))
    return marker | {"recharges":result,"asynchronous_series_pair_upper":aggregate(result)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,rows,method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh charge-envelope study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned charge-envelope method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,evaluate(plan,rows,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned charge-envelope result")
    if args.action == "replay":
        need(study.read_bytes() == emit(evaluate(plan,rows,marker)), "byte-identical charge-envelope replay")
        print(args.study_sha256)
    else:
        from audit_charge_power import audit
        sys.stdout.buffer.write(emit(audit(plan,rows,read(study),marker)|{"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
