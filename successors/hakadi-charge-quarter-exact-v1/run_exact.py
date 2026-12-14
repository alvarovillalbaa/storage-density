"""Decide exact four-quarter matches for two string counts per voltage cap."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import ceil
from pathlib import Path
import sys

from algebra import add, negate, polynomial, sign, slices, solve, unit

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
QUARTERS = HERE.with_name("hakadi-charge-quarter-window-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-quarter-window-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(QUARTERS))
import run_quarters as prior
from run_quarters import (
    I_SCALE, MICRO, LiteralMeans, MeanMarks, Trace, allowed_starts, bounds, claim,
    digest, eligible_pairs, emit, literal_starts, metric_floor, need, opposite_order,
    phase, preparation, read, source_phase, value,
)


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["quarter_window_receipt_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"]
         and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified four-quarter bounds")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,_,method = prior.bind()
    before = QUARTERS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same exact quarter-window study")
    files = ("protocol.json","README.md","algebra.py","run_exact.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(before),freeze


def current_curves(model, a, b, literal):
    span = model.window//4
    for i in range(4):
        x,y = a+i*span,b+i*span
        p,q = value(model,x,span,literal),value(model,y,span,literal)
        if literal:
            curvature = 2*(p+q-2*value(model,Q(x+y,2),span,True))
            slope = q-p-curvature
        else:
            slope = (y-x)*Q(model.current_at(x+span)[1]-model.current_at(x)[1],span*I_SCALE)
            curvature = q-p-slope
        yield p,slope,curvature


def power_at(model, a, b, coordinate, literal):
    power = model.power.mean if literal else lambda t: model.power.mark(t)[0]
    u,radical,disc = coordinate
    if not radical:
        return power(a+(b-a)*u),Q(0),disc
    p0,p3 = power(a),power(b)
    if literal:
        third = Q(b-a,3)
        f1,f2 = power(a+third),power(b-third)
        p1 = (18*f1-9*f2-5*p0+2*p3)/6
        p2 = (18*f2-9*f1-5*p3+2*p0)/6
    else:
        p1 = p0+Q(b-a,3)*model.power.mark(a)[1]
        p2 = p3-Q(b-a,3)*model.power.mark(b)[1]
    return polynomial((p0,3*(p1-p0),3*(p2-2*p1+p0),p3-3*p2+3*p1-p0),coordinate)


def window_key(piece):
    return piece.trace,piece.start,piece.stop


class Coverage:
    def __init__(self, traces, total, counts, literal, budget):
        self.traces = traces
        self.literal = literal
        self.requirement = {n:total/n for n in counts}
        self.floor = {n:ceil(MICRO*target) for n,target in self.requirement.items()}
        self.budget = budget
        self.candidates = {n:Counter() for n in counts}
        self.best = {}
        self.curves = lru_cache(maxsize=4096)(self.curves)

    def curves(self, trace, a, b):
        return tuple(current_curves(self.traces[trace].model,a,b,self.literal))

    def match(self, parts, curves, coordinates):
        u,v = coordinates
        need(unit(u) and unit(v),"match inside both voltage-eligible pieces")
        means = [polynomial(c,u) for c in curves[0]]
        need(all(sign(add(x,negate(polynomial(c,v))))==0
                 for x,c in zip(means,curves[1],strict=True)),"four exact mean equalities")
        power = [power_at(self.traces[p.trace].model,p.start,p.stop,t,self.literal)
                 for p,t in zip(parts,coordinates,strict=True)]
        return add(*power), {"discriminant":u[2],"quarter_means_A":[x[:2] for x in means],
                            "windows":[{"trace_index":p.trace,"start_piece_ms":[p.start,p.stop],
                                        "normalized_start":t[:2],"terminal_power_W":w[:2]}
                                       for p,t,w in zip(parts,coordinates,power,strict=True)]}

    def cover(self, a, b, counts):
        remaining = set(counts)
        found = {}
        stack = [(a,b)]
        refinements = 0
        classifications = Counter()
        unresolved = set()
        while stack and remaining:
            a,b = stack.pop()
            relevant = [n for n in counts if n in remaining and metric_floor(a,b,self.floor[n])==0]
            if not relevant:
                continue
            parts = (a.base,b.base)
            key = tuple(window_key(p) for p in parts)
            curves = tuple(self.curves(*row) for row in key)
            rank,roots = solve(*curves,reverse=self.literal)
            classifications[rank] += 1
            for coordinates in slices(*curves) if rank=="low_rank" else roots:
                power,witness = self.match(parts,curves,coordinates)
                for n in relevant:
                    if sign((power[0]-self.requirement[n],power[1],power[2]))>=0:
                        record = (key,coordinates)
                        if n not in found or record<found[n][0]:
                            found[n] = (record,witness | {"combined_terminal_power_W":power[:2]})
            remaining.difference_update(found)
            relevant = [n for n in relevant if n in remaining]
            if rank!="low_rank" or not relevant:
                continue
            widths = [p.stop-p.start for p in parts]
            if not max(widths):
                continue
            if refinements==self.budget:
                unresolved.update(relevant)
                continue
            axis = 0 if widths[0]>=widths[1] else 1
            p = parts[axis]
            trace = self.traces[p.trace]
            middle = Q(p.start+p.stop,2)
            for start,stop in ((middle,p.stop),(p.start,middle)):
                child = bounds(trace,trace.piece(start,stop),self.literal)
                stack.append((child,b) if axis==0 else (a,child))
            refinements += 1
        return found,unresolved-found.keys(),classifications,refinements

    def run(self, cap):
        counts = tuple(self.floor)
        floor = min(self.floor.values())
        domains = literal_starts if self.literal else allowed_starts
        parts = preparation(self.traces,cap,floor,domains,self.literal)
        pairs = opposite_order if self.literal else eligible_pairs
        classes = Counter()
        refinements = 0
        for a,b in pairs(parts,floor):
            eligible = [n for n in counts if a.base.upper+b.base.upper>=self.floor[n]]
            overlaps = metric_floor(a,b,floor)==0
            for n in eligible:
                self.candidates[n]["current_and_power_pairs"] += 1
                if overlaps:
                    self.candidates[n]["algebra_pairs"] += 1
            if not overlaps:
                continue
            found,unresolved,classified,steps = self.cover(a,b,eligible)
            classes.update(classified)
            refinements += steps
            for n in unresolved:
                self.candidates[n]["unresolved_pairs"] += 1
            for n,match in found.items():
                self.candidates[n]["witness_pairs"] += 1
                if n not in self.best or match[0]<self.best[n][0]:
                    self.best[n] = match
        cases = []
        for n in counts:
            tallies = self.candidates[n]
            outcome = "witness" if n in self.best else "unresolved" if tallies["unresolved_pairs"] else "excluded"
            cases.append({"count":n,"required_pair_W":self.requirement[n],"status":outcome,
                          "witness":self.best[n][1] if n in self.best else None,
                          **{k:tallies[k] for k in ("current_and_power_pairs","algebra_pairs","witness_pairs","unresolved_pairs")}})
        return {"cap_ticks":cap,"voltage_and_power_relevant_start_pieces":len(parts),
                "linear_systems":dict(classes),"subdivisions":refinements,"counts":cases}


def build(plan,inputs,before,marker,literal=False):
    _,rq,entries,_,source = inputs
    traces = []
    samples = 0
    for i,entry in enumerate(entries):
        if literal:
            raw = source_phase(entry,rq["selection"])
            points = [(t,v,amp) for _,t,v,amp in raw]
            old = next(x for x in source["recharges"] if x["file"]==entry["name"])
            need([raw[0][0],raw[-1][0]]==old["csv_rows_inclusive"] and len(points)==old["samples"],"complete literal trace extent")
        else:
            points,_,_ = phase(entry,rq)
        model = (LiteralMeans if literal else MeanMarks)(points,rq["window_ms"],rq["maximum_observed_gap_ms"])
        traces.append(Trace(i,entry["cell"],points,model))
        samples += len(points)
    need(samples==before["source_samples"] and rq["window_ms"]==before["charge_window_ms"],"same sample and time domain")
    total = Q(before["pack_terminal_requirement_W"])
    result = []
    for case in before["cases"]:
        need(Q(case["minimum_worst_quarter_difference_A"][0])>0,"positive lower bound at earlier string count")
        counts = [case["count"]+i for i in plan["increments_over_half_window_minimum"]]
        coverage = Coverage(traces,total,counts,literal,plan["maximum_low_rank_subdivisions_per_pair"])
        card = coverage.run(case["cap_ticks"])
        coverage.curves.cache_clear()
        result.append(card | {"half_window_minimum":case["count"]})
        print(f"Checked cap {case['cap_ticks']}: {[r['status'] for r in card['counts']]}",file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":rq["window_ms"],"quarter_ms":before["quarter_ms"],
                     "source_samples":samples,"pack_terminal_requirement_W":total,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh exact-match study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned exact-match method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned exact-match result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same exact four-quarter decisions")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],
                                      "counts_checked":sum(len(r["counts"]) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
