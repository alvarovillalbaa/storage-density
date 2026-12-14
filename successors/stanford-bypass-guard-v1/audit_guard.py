"""Check the gain enclosure from raw workbook projections in Decimal."""

from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from itertools import product
import json
import sys

from run_guard import BYPASS, HERE, bind, digest, load, require


def voltage_ceiling(traces, earlier, later):
    peaks = []
    for j in traces:
        left = earlier[j]
        right = min(later[j], min(later.values()))
        if right < left:
            continue
        survivors = [t for k,t in traces.items() if k != j]
        values = [left, right]
        values.extend(q for t in survivors for q in t.q if left < q < right)
        peaks.append(max(sum(t.at(q) for t in survivors) for q in values))
    return max(peaks)


def tail(traces, segments, landmark, drop):
    extras = []
    for ids, start, stop, raw, loss in reversed(segments):
        if stop <= landmark:
            break
        if start >= landmark:
            extras.append(raw-loss)
        else:
            extras.append(sum(traces[k].work(stop)-traces[k].work(landmark) for k in ids) -
                          (len(traces)-len(ids))*drop*(stop-landmark))
    return sum(extras)


def main():
    plan = load(HERE/"protocol.json")
    owner, (series, _, _), parent = bind(plan)
    sys.path.insert(0,str(BYPASS))
    try:
        from audit import raw_cells, replay, segments
    finally:
        sys.path.pop(0)
    reference = owner.import_path("guard_raw_series", owner.PARENT/"audit-v1.0.1.py")
    data = load(HERE/"results/study.json")
    require(digest(HERE/"freeze.json") == data["freeze_sha256"], "same guarded bypass freeze")
    require(reference.SOURCE == series.RAW, "same bound archive")
    baseline = {(r["model"],r["ambient_C"],r["rate_C"]):r for r in parent["cases"]
                if Q(r["cell_floor_V"]) == Q(plan["cell_floor_V"])}
    audited, mixed = 0, 0
    outcomes = defaultdict(list)
    with localcontext() as ctx:
        ctx.prec = 72
        roster = raw_cells(reference.SOURCE,reference)
        seen = set()
        for row in data["cases"]:
            ident = row["model"], row["ambient_C"], row["rate_C"]
            require(ident in baseline and ident not in seen, "distinct paired archive conditions")
            seen.add(ident)
            traces = roster[ident]
            cutoff = D(plan["cell_floor_V"])
            late = {k: reference.first_below(zip(t.q,t.v),cutoff)[1] for k,t in traces.items()}
            late_stages = [segments(traces,late,b) for b in (False,True)]
            require(set(row["by_error_V"]) == set(plan["error_halfwidths_V"]), "all error levels")
            for error, values in row["by_error_V"].items():
                e = D(error)
                early = {k: reference.first_below(zip(t.q,t.v),cutoff+2*e)[1] for k,t in traces.items()}
                require(set(values["early_cutoff_Ah"]) == set(values["latest_cutoff_Ah"]) == set(map(str,traces)),
                        "all cell cutoffs")
                for k in early:
                    reference.match(values["early_cutoff_Ah"][str(k)],early[k],"earliest true cutoff charge")
                    reference.match(values["latest_cutoff_Ah"][str(k)],late[k],"latest true cutoff charge")
                early_stages = [segments(traces,early,b) for b in (False,True)]
                require(set(values["arms"]) == set(plan["bus_floors_V"]) and
                        all(set(v) == set(plan["bypass_drops_V"]) for v in values["arms"].values()), "all matched arms")
                peak = voltage_ceiling(traces,early,late)
                for floor, drop in product(plan["bus_floors_V"],plan["bypass_drops_V"]):
                    f,d = D(floor),D(drop)
                    saved = values["arms"][floor][drop]
                    ef, lf = [replay(s[0],traces,f,D(0),reference.EPS) for s in (early_stages,late_stages)]
                    eb, lb = [replay(s[1],traces,f,d,reference.EPS) for s in (early_stages,late_stages)]
                    low = tail(traces,eb[-1],lf[1],d)
                    high = D(0) if peak-d <= f else lb[4]-ef[4]
                    label = ("guaranteed_gain" if low > reference.EPS else
                             "zero_gain" if abs(high) <= reference.EPS else "unresolved")
                    require(saved["class"] == label, "identical classification")
                    for value,target in zip(saved["paired_gain_Wh"], (D(low),high), strict=True):
                        reference.match(value,target,"paired gain bound")
                    reference.match(saved["first_post_bypass_voltage_ceiling_V"],peak-d,"first bypass voltage envelope")
                    for pair, policy in (([eb,lb], "bypass"),([ef,lf], "fixed")):
                        for arm,extreme in zip(pair,saved[f"{policy}_work_extrema_Wh"],strict=True):
                            reference.match(extreme,arm[4],"attained work extrema")
                    reference.match(saved["early_corner_gain_Wh"],eb[4]-ef[4],"early gain witness")
                    reference.match(saved["late_corner_gain_Wh"],lb[4]-lf[4],"late gain witness")
                    if not e:
                        require(saved["paired_gain_Wh"][0] ==
                                baseline[ident]["bus_floors_V"][floor]["bypass_drop_V"][drop]["incremental_work_Wh"],
                                "exact parent parity")
                    if (error,floor,drop) == ("0.025","12","0.10"):
                        require(len(saved["alternating_bias_gain_Wh"]) == 2, "both mixed-bias witnesses")
                        for parity,witness in enumerate(saved["alternating_bias_gain_Wh"]):
                            cuts = {k: (early[k] if k%2 == parity else late[k]) for k in traces}
                            base = replay(segments(traces,cuts,False),traces,f,D(0),reference.EPS)
                            arm = replay(segments(traces,cuts,True),traces,f,d,reference.EPS)
                            reference.match(witness,arm[4]-base[4],"alternating bias gain")
                            require(low-reference.EPS <= arm[4]-base[4] <= high+reference.EPS,"mixed-bias enclosure")
                            mixed += 1
                    outcomes[error,floor,drop].append(saved)
                    audited += 1

        require(seen == roster.keys() == baseline.keys() and audited == 288 and mixed == 24,"complete raw audit")
        for (error,floor,drop),arms in outcomes.items():
            saved = data["summary"][error][floor][drop]
            bounds = list(zip(*(a["paired_gain_Wh"] for a in arms)))
            require(saved["counts"] == Counter(a["class"] for a in arms) and
                    list(map(Q,saved["mean_gain_bounds_Wh"])) == [sum(map(Q,b))/len(b) for b in bounds] and
                    Q(saved["highest_first_bypass_voltage_ceiling_V"]) ==
                    max(Q(a["first_post_bypass_voltage_ceiling_V"]) for a in arms), "summary parity")
    print(json.dumps({"status":"PASS","audited_arms":audited,"mixed_bias_witnesses":mixed,
                      "samples":154170,"decimal_precision_digits":72}))


if __name__ == "__main__":
    main()
