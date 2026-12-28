"""Independently sweep raw rational chords and enumerate removal subsets."""

from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from gzip import open as gzip_open
from functools import cache
from itertools import accumulate, combinations, groupby
import json

from run_headroom import HERE, bind, check, digest, read


class RawCurve:
    def __init__(self, samples):
        self.q = [Q(0)]
        for (t0,_,i0),(t1,_,i1) in zip(samples,samples[1:]):
            dq = (t0-t1)*(i0+i1)/7200
            check(dq > 0,"positive archived charge step")
            self.q.append(self.q[-1]+dq)
        self.v = [v for _,v,_ in samples]
        self.running_low = list(accumulate(self.v,min))

    def value(self,q):
        j = bisect_left(self.q,q)
        if self.q[j] == q:
            return self.v[j]
        i = j-1
        return (self.v[i]*(self.q[j]-q)+self.v[j]*(q-self.q[i]))/(self.q[j]-self.q[i])

    def cutoff(self,level):
        for j,v in enumerate(self.v):
            if v <= level:
                if j == 0:
                    return Q(0)
                x,y = self.v[j-1:j+1]
                a,b = self.q[j-1:j+1]
                return b-(level-y)*(b-a)/(x-y)
        raise ValueError("Observed first passage required")

    def available(self,q,low,high):
        value = self.value(q)
        return value <= high if q == 0 else low <= value <= high and value < self.running_low[bisect_left(self.q,q)-1]

    def refinement(self,stop,low,high):
        for i,(a,b) in enumerate(zip(self.q,self.q[1:])):
            if a >= stop:
                break
            yield a
            x,y = self.v[i:i+2]
            if x > y:
                for target in {low,high,self.running_low[i]}:
                    if y < target < x:
                        crossing = (a*(target-y)+b*(x-target))/(x-y)
                        if crossing < stop:
                            yield crossing


def raw_conditions(source):
    by_case = defaultdict(dict)
    count = 0
    with gzip_open(source,"rt",encoding="ascii",newline="") as stream:
        for workbook,group in groupby(csv.DictReader(stream),lambda r:r["workbook"]):
            chem,cell,speed,temp = workbook.removesuffix(".xlsx").split("_")
            key = chem,int(temp.removesuffix("degC")),int(speed.removesuffix("C"))
            index = int(cell[1:])
            check(index not in by_case[key],"unique archive cell-condition")
            samples = [tuple(Q(r[key]) for key in ("step_s","voltage_v","current_a")) for r in group]
            count += len(samples)
            by_case[key][index] = RawCurve(samples)
    check(count == 154170 and len(by_case) == 12 and all(set(v) == set(range(1,7)) for v in by_case.values()),
          "complete independent source roster")
    return by_case,count


def nonempty_subsets(allowed,mandatory):
    for n in range(1,len(allowed)+1):
        yield from (s for s in combinations(allowed,n) if mandatory <= set(s))


def envelope(curves,low,high,drops,at,old):
    latest = {i:p.cutoff(low) for i,p in curves.items()}
    earliest = {i:p.cutoff(high) for i,p in curves.items()}
    check(all(latest[i] == Q(old["latest_cutoff_Ah"][str(i)]) and earliest[i] == Q(old["early_cutoff_Ah"][str(i)])
              for i in curves),"raw first-passage parity")
    last = min(latest.values())
    first = min(earliest.values())
    grid = sorted({Q(0),last} | {q for p in curves.values() for q in p.refinement(last,low,high)})
    partition = []
    for a,b in zip(grid,grid[1:]):
        partition.extend(((a,a),(a,b)))
    partition.append((last,last))
    minima = defaultdict(list)
    maxima = defaultdict(list)
    running = sum(at(Q(0)).values())
    comparisons = 0
    for a,b in partition:
        left = at(a)
        right = at(b)
        running = min(running,sum(left.values()))
        if b < first:
            continue
        probe = (a+b)/2
        allowed = [i for i,p in curves.items() if p.available(probe,low,high)]
        must_drop = {i for i,t in latest.items() if a == b == t}
        for removed in nonempty_subsets(allowed,must_drop):
            comparisons += 1
            survivors = set(curves)-set(removed)
            v1,v2 = (sum(v[k] for k in survivors) for v in (left,right))
            for drop in drops:
                u1,u2 = v1-drop*len(removed),v2-drop*len(removed)
                lo = min(running,u1,u2)
                minima[drop].append((lo,a == b or u1 == u2 or running <= min(u1,u2)))
                maxima[drop].append(min(running,max(u1,u2)))
    cards = {}
    for drop in drops:
        minimum = min(x for x,_ in minima[drop])
        cards[drop] = minimum,any(x == minimum and fixed for x,fixed in minima[drop]),max(maxima[drop])
    return cards,comparisons,grid,latest


def main():
    plan = read(HERE/"protocol.json")
    series,_,parent = bind(plan)
    result = read(HERE/"results/study.json")
    check(result["freeze_sha256"] == digest(HERE/"freeze.json"),"same frozen headroom result")
    roster,samples = raw_conditions(series.RAW)
    keys = lambda r: (r["model"],r["ambient_C"],r["rate_C"])
    previous = {keys(r):r for r in parent["cases"]}
    drops = list(map(Q,plan["drops_V"]))
    low = Q(plan["cutoff_V"])
    seen = set()
    arms = comparisons = witnesses = 0
    labels,unresolved = defaultdict(Counter),defaultdict(Counter)
    example = None
    for row in result["cases"]:
        k = keys(row)
        check(k in roster and k not in seen,"same observed cases")
        seen.add(k)
        curves = roster[k]

        @cache
        def at(q):
            return {i:p.value(q) for i,p in curves.items()}

        check(set(row["by_bias_V"]) == set(plan["bias_halfwidths_V"]),"all error widths")
        for err,stats in row["by_bias_V"].items():
            old = previous[k]["by_error_V"][err]
            high = low+2*Q(err)
            extrema,candidates,grid,latest = envelope(curves,low,high,drops,at,old)
            comparisons += candidates
            check(set(stats["drops_V"]) == set(plan["drops_V"]),"all bypass losses")
            for drop,card in stats["drops_V"].items():
                a,attained,b = extrema[Q(drop)]
                check((Q(card["infimum_V"]),card["infimum_attained"],Q(card["supremum_V"])) == (a,attained,b),
                      "exact extrema and minimum attainment")
                event = card["minimum_event"]
                check((event is not None) == attained,"realized minimum witness")
                if event is not None:
                    q = Q(event["first_charge_Ah"])
                    removed = set(event["removed"])
                    volts = at(q)
                    check(q <= min(latest.values()) and {i for i,t in latest.items() if t == q} <= removed and
                          all(curves[i].available(q,low,high) for i in removed),"admissible first cut set")
                    reachable = min(sum(at(x).values()) for x in [q,*grid[:bisect_left(grid,q)]])
                    post = sum(volts[j] for j in curves.keys()-removed)-Q(drop)*len(removed)
                    check(min(reachable,post) == a,"minimum attained by the saved event")
                    witnesses += 1
                    if (k,err,drop) == (("NCA",25,3),"0.025","0.10"):
                        bias = {i: low+Q(err)-(max(low,volts[i]) if i in removed else low) for i in curves}
                        check(all(-Q(err) <= x <= Q(err) for x in bias.values()),"realized bias vector")
                        actual = {i:p.cutoff(low+Q(err)-bias[i]) for i,p in curves.items()}
                        check(min(actual.values()) == q and {i for i,t in actual.items() if t == q} == removed,
                              "direct replay of NCA minimum bias vector")
                        example = {"first_charge_Ah":float(q),"post_bypass_V":float(post),
                                   "removed":sorted(removed),"bias_mV":{i:float(v*1000) for i,v in bias.items()}}
                check(set(card["floors_V"]) == set(plan["bus_floors_V"]),"all registered floor decisions")
                for floor,decision in card["floors_V"].items():
                    f = Q(floor)
                    labels_now = ("zero_gain" if b <= f else "bias_sensitive" if a < f or (attained and a == f)
                                  else "guaranteed_gain")
                    before = old["arms"][floor][drop]["class"]
                    check(decision == {"label":labels_now,"parent_label":before},"same strict floor decision")
                    identity = (err,floor,drop)
                    labels[identity][labels_now] += 1
                    if before == "unresolved":
                        unresolved[identity][labels_now] += 1
                    arms += 1
        at.cache_clear()
    check(seen == roster.keys() == previous.keys() and arms == 288,"all registered arms")
    for (error,floor,drop),counts in labels.items():
        check(result["summary"][error][floor][drop] == {"counts":counts,
              "parent_unresolved":unresolved[error,floor,drop]},"summary parity")
    print(json.dumps({"status":"PASS","samples":samples,"arms":arms,"removal_subset_checks":comparisons,
                      "attained_minima_replayed":witnesses,"primary_NCA_minimum_witness":example}))


if __name__ == "__main__":
    main()
