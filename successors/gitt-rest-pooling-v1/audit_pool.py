"""Verify all charge enclosures and pooled slope claims independently."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
import gzip
from itertools import pairwise

from run_pool import HERE, MARKER, OWNER, STUDY, TAPE, digest, encode, marker, need, read, source, verify_freeze


def dyadic(token):
    body, power = token.lower().split("p")
    unsigned = body.lstrip("-")
    integer, fractional = unsigned.removeprefix("0x").split(".")
    return (-1 if body.startswith("-") else 1) * int(integer + fractional, 16) * Q(2)**(
        int(power) - 4*len(fractional))


def independent_charge(anchor, plan, saved, numbers):
    audit = defaultdict(dict)
    expected = {(row["rest_label_min"], row["pulse"]): row["source_first"] for row in anchor["pulses"]}
    counts = Counter()
    kept = None
    with gzip.open(OWNER / TAPE, "rt", encoding="ascii", newline="") as stream:
        rows = csv.reader(stream)
        need(next(rows) == ["rest_label_minutes", "source_row", "time_s_hex", "current_A_hex", "voltage_V_hex"],
             "electrical tape schema")
        for label, idx, clock, amps, _ in rows:
            name, index = int(label), int(idx)
            t, a = dyadic(clock), -dyadic(amps)
            if kept != name:
                need(name not in counts and index == 0 and t == 0, "literal origin")
                center = width = Q(0)
                pulse, prior_active = 0, False
            else:
                dt = t - last_time
                need(dt > 0, "monotone clocks")
                center += (a + last_amp) * dt / 2
                width += abs(a - last_amp) * dt / 2
            active = a >= Q(1,2)
            if active and not prior_active:
                pulse += 1
                need(expected[name, pulse] == index, "independent pulse-start identity")
                audit[pulse][name] = ((center-width)/3600, (center+width)/3600)
            need(index == counts[name], "all source rows consumed in order")
            counts[name] += 1
            kept, last_time, last_amp, prior_active = name, t, a, active
    need(sum(counts.values()) == 176320 and dict(counts) == {int(k): v for k,v in numbers.items()},
         "every source charge cohort")
    need(len(audit) == len(saved) == 38 and all(sorted(x) == plan["labels_minutes"] for x in audit.values()),
         "all 190 pulse start ranges")
    threshold = Q(plan["charge_spread_threshold_Ah"])
    for ordinal, row in enumerate(saved,1):
        bank = audit[ordinal]
        need(row["pulse"] == ordinal and {int(k):tuple(map(Q,v)) for k,v in row["by_label_Ah"].items()} == bank,
             "individual charge brackets")
        low, high = span_range(list(bank.values()))
        state = ("within_half_step" if high <= threshold else
                 ("exceeds_half_step" if low > threshold else "bracket_crosses_half_step"))
        need([low, high] == list(map(Q,row["spread_Ah"])) and state == row["half_step_status"],
             "exact relative charge spread")
    return audit


def span_range(box):
    pairs = [(a[0]-b[1], a[1]-b[0]) for i,a in enumerate(box) for j,b in enumerate(box) if i!=j]
    return max([Q(0), *(x for x,_ in pairs)]), max([Q(0), *(y for _,y in pairs)])


def span_feasible(box, amount):
    # The left edge of a width-D band must lie in every [lo_i-D, hi_i].
    return max(a-amount for a,_ in box) <= min(b for _,b in box)


def reachable(box, times, direction, rate, infinitesimal=False):
    lo, hi = (box[0][0], Q(0)), (box[0][1], Q(0))
    for (start, end),(a,b) in zip(pairwise(times), box[1:], strict=True):
        dt = end-start
        if direction == "nondecreasing":
            right = (b, Q(0)) if rate is None else (hi[0]+rate*dt, hi[1]-infinitesimal*dt)
            lo, hi = max(lo,(a,Q(0))), min(right,(b,Q(0)))
        else:
            left = (a, Q(0)) if rate is None else (lo[0]-rate*dt, lo[1]+infinitesimal*dt)
            lo, hi = max(left,(a,Q(0))), min(hi,(b,Q(0)))
        if lo>hi:
            return False
    return True


def check_value(xs, box):
    return len(xs) == len(box) and all(lo <= v <= hi for v,(lo,hi) in zip(xs, box, strict=True))


def check_card(row, inner, outer, labels):
    interval = []
    for box, role in ((inner,"constant_inner"), (outer,"constant_outer")):
        lo, hi = max(a for a,_ in box), min(b for _,b in box)
        expected = [lo,hi] if lo<=hi else None
        stored = None if row[role] is None else list(map(Q,row[role]))
        need(stored == expected, "exact constant-slope intersection")
        interval.append(expected)
    status = "compatible" if interval[0] is not None else ("excluded" if interval[1] is None else "unresolved")
    need(status == row["constant_status"], "directed constant-slope decision")
    spread = list(map(Q,row["min_spread_V_per_sqrt_s"]))
    for box, val in zip((outer,inner),spread,strict=True):
        need(val>=0 and span_feasible(box,val) and
             (val == 0 or max(lo-val for lo,_ in box)==min(hi for _,hi in box)), "sharp minimum spread")
    xs = list(map(Q,row["min_spread_inner_witness"]))
    need(check_value(xs,inner) and max(xs)-min(xs)==spread[1], "attainable span witness")
    for direction in ("nondecreasing","nonincreasing"):
        rec=row["monotone"][direction]
        bound = rec["minimum_rate_bracket"]
        fixed=[]
        for k,box in enumerate((outer,inner)):
            val = Q(bound[k]) if bound is not None and bound[k] is not None else None
            if val is None:
                need(not reachable(box,labels,direction,None), "no ordered slopes at any rate")
            else:
                need(val>=0 and reachable(box,labels,direction,val) and
                     (val==0 or not reachable(box,labels,direction,val,True)), "sharp monotone variation rate")
            fixed.append(val)
        tag = "compatible" if fixed[1] is not None else ("excluded" if fixed[0] is None else "unresolved")
        need(tag==rec["status"], "same order status")
        if fixed[1] is None:
            need(rec["inner_witness"] is None, "no forbidden witness")
        else:
            witness=list(map(Q,rec["inner_witness"]))
            sign=1 if direction=="nondecreasing" else -1
            need(check_value(witness,inner) and all(0<=sign*(b-a)<=fixed[1]*(j-i)
                 for (a,b),(i,j) in zip(pairwise(witness),pairwise(labels),strict=True)),
                 "attained monotone inner slope trace")
    return status


def index_rows(report):
    return {(r["budget_V"],r["pulse"],r["rest_label_minutes"]):
            {f["family"]:f for f in r["families"]} for r in report["rows"]}


def audit(plan, pin, data, pins, report):
    need(report["study"] == plan["study"] and report["freeze_sha256"] == pin and
         report["input_files_sha256"] == pins, "same source report")
    charge = independent_charge(data["pulse"],plan,report["charge_at_pulse_start"],report["samples_by_record"])
    slope, transfer = index_rows(data["slope"]), index_rows(data["transfer"])
    need(len(slope) == len(transfer) == 73 and set(slope) == set(transfer), "same slope and transfer rows")
    buckets = defaultdict(list)
    for budget,pulse,label in slope:
        buckets[budget,pulse].append(label)
    counts, primary = ({key:Counter() for key in plan["policies"]} for _ in range(2))
    covered = Counter()
    groups = report["pooled"]
    need(len(groups) == len(buckets) and {(r["budget_V"],r["pulse"]) for r in groups} == set(buckets),
         "all canonical ordinal-budget groups")
    for result in groups:
        key = result["budget_V"],result["pulse"]
        labels = sorted(buckets[key])
        need(result["rest_labels_minutes"]==labels, "unaltered cohort labels")
        if len(labels)==1:
            need(not result["families"] and "charge_spread_Ah" not in result, "singleton cannot substantiate pooling")
            covered["singleton_groups"] += 1
            continue
        covered["multi_record_groups"] += 1
        need(list(map(Q,result["charge_spread_Ah"]))==list(span_range([charge[key[1]][t] for t in labels])),
             "matched charge spread")
        need(set(result["families"])==set(plan["families"]), "each history family")
        for family,cards in result["families"].items():
            need(set(cards)==set(plan["policies"]), "all peak-cap policies")
            for policy,row in cards.items():
                inner,outer,excluded=[],[],[]
                for label in labels:
                    k=(*key,label)
                    if policy=="held_out_rate_cap":
                        orig=transfer[k][family]
                        if orig["status"]!="COMPATIBLE":
                            excluded.append([label,orig["status"]])
                            continue
                        est=orig["projection"]
                    else:
                        est=slope[k][family]["projections"][1 if policy=="without_rate_cap" else 0]
                    inner.append(tuple(Q(x["point_V_per_sqrt_s"][0]) for x in est["endpoints"]))
                    outer.append(tuple(Q(x["outer_slope_V_per_sqrt_s"]) for x in est["endpoints"]))
                if excluded:
                    status="individual_exclusion" if any(v=="EXCLUDED" for _,v in excluded) else "individual_unresolved"
                    need(row=={"constant_status":status,"nonadmitted_labels":excluded}, "explicit source refusal")
                else:
                    status=check_card(row,inner,outer,labels)
                    covered["verified_joint_slope_roles"]+=1
                counts[policy][status]+=1
                if key[0]==plan["primary_budget_V"]:
                    primary[policy][status]+=1
    expected={"all_pooled_constant":counts,"primary_pooled_constant":primary,
              "multi_record_groups":covered["multi_record_groups"],"singleton_groups":covered["singleton_groups"]}
    need(report["counts"]==expected,"complete comparison summary")
    return {"status":"PASS","verified_current_rows":sum(report["samples_by_record"].values()),
            "verified_pulse_starts":sum(map(len,charge.values())),"pooling_counts":covered}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256",required=True)
    parser.add_argument("--study-sha256",required=True)
    args=parser.parse_args()
    plan=read(HERE/"protocol.json")
    data,pins=source(plan)
    verify_freeze(plan,args.freeze_sha256,pins)
    need(digest(STUDY)==args.study_sha256 and MARKER.read_bytes()==encode(marker(args.freeze_sha256)),
         "pooling study and exclusive marker")
    print(encode(audit(plan,args.freeze_sha256,data,pins,read(STUDY)) |
                 {"study_sha256":args.study_sha256}).decode(),end="")


if __name__=="__main__":
    main()
