"""Bound the common calorimeter gain error compatible with heat discrimination."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import product
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-calorimetry-pair-v1")
RECEIPT = OWNER / "docs/results/2026/12-04/lfp-calorimetry-pair-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_calorimetry as parent
from run_calorimetry import I, claim, digest, enclosure, encode, gap, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["pair_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified differential calorimetry baseline")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in sources.items():
        src = OWNER / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want, "confined pinned heat laws")
    prior, factor, delta, fit, laws, method = parent.bind()
    need(read(parent.FREEZE) == method and digest(parent.FREEZE) == receipt["freeze_sha256"] and
         digest(parent.RESULT) == receipt["study_sha256"], "same certified source design and heat polynomials")
    files = ("README.md", "protocol.json", "run_gain.py", "audit_gain.py")
    freeze = {"study": plan["study"], "source_sha256": sources, "files_sha256": {n: digest(HERE/n) for n in files}}
    return plan, prior, factor, delta, fit, laws, read(parent.RESULT), freeze


def heat_curves(data):
    curves = {}
    for law, row in data.items():
        lo, hi = map(Q, row["enthalpy_slope_J_mol"])
        coeff = [I(*map(Q, bounds)) for bounds in row["enthalpy_power_coefficients_J_mol"]]
        coeff[1] = coeff[1] - I((lo+hi)/2)
        curves[law] = (coeff, (hi-lo)/2)
    return curves


def coefficients(poly, a, b):
    degree = len(poly)-1
    shifted = [I((b-a)**k)*sum((I(comb(j,k)*a**(j-k))*poly[j] for j in range(k,degree+1)), I(0))
               for k in range(degree+1)]
    return [sum((I(Q(comb(i,k),comb(degree,k)))*shifted[k] for k in range(i+1)), I(0)) for i in range(degree+1)]


class Design:
    def __init__(self, plan, prior, curves, radius):
        self.plan, self.curves, self.radius = plan, curves, radius
        self.target, self.alternatives = prior["target_law"], prior["alternative_laws"]
        self.domain = tuple(map(Q, prior["nominal_composition_domain"]))
        self.spacing = Q(prior["minimum_nominal_pair_spacing"])
        self.fixed = tuple(map(Q, plan["nominal_witness_pair"]))
        self.cutoff = 4*Q(plan["independent_heat_error_per_read_J_mol"])

        @lru_cache(maxsize=32)
        def translated(law, offset):
            poly = self.curves[law][0]
            return [sum((I(comb(j,k)*offset**(j-k))*poly[j] for j in range(k,len(poly))), I(0))
                    for k in range(len(poly))]

        @lru_cache(maxsize=16384)
        def series(law, offset, span):
            return coefficients(translated(law,offset), *span)

        @lru_cache(maxsize=16384)
        def heat(law, x):
            return enclosure(self.curves[law][0], x-radius, x+radius)

        self.series, self.heat = series, heat

    def bounds(self, pair):
        x,y = pair
        span = I(y-x-2*self.radius, y-x+2*self.radius)
        return {law: self.heat(law,y)-self.heat(law,x)+I(-r,r)*span for law,(_,r) in self.curves.items()}

    def witness(self, pair, gain):
        actual = self.bounds(pair)
        indicated = {law: I(1-gain,1+gain)*value for law,value in actual.items()}
        by_law = {law: gap(indicated[self.target],indicated[law]) for law in self.alternatives}
        return {"composition_pair": pair, "thermodynamic_J_mol": {k: v.bounds() for k,v in actual.items()},
                "indicated_before_residual_J_mol": {k: v.bounds() for k,v in indicated.items()},
                "separation_by_alternative_J_mol": by_law, "guaranteed_separation_J_mol": min(by_law.values())}

    def cover(self, gain):
        endpoints = tuple(sorted({1-gain,1+gain}))
        pads = {law: [(gt,ga,gt*self.curves[self.target][1]+ga*self.curves[law][1])
                      for gt,ga in product(endpoints,repeat=2)] for law in self.alternatives}
        shifts = tuple(sorted({-self.radius,self.radius}))

        @lru_cache(maxsize=8192)
        def contrast(law, span, gt, ga):
            lo,hi = [],[]
            for dx,dy in product(shifts,repeat=2):
                a = self.series(self.target,dx,span)
                b = self.series(law,dy,span)
                lo.append(min(gt*x.lo-ga*y.hi for x,y in zip(a,b,strict=True)))
                hi.append(max(gt*x.hi-ga*y.lo for x,y in zip(a,b,strict=True)))
            return max(lo),min(hi)

        def upper(box):
            x,y = box
            width = y[1]-x[0]+2*self.radius
            all_limits = []
            for law in self.alternatives:
                above,below = [],[]
                for gt,ga,pad in pads[law]:
                    lx,hx = contrast(law,x,gt,ga)
                    ly,hy = contrast(law,y,gt,ga)
                    above.append(hy-lx+width*pad)
                    below.append(hx-ly+width*pad)
                all_limits.append(max(0,min(above),min(below)))
            return min(all_limits)

        best = self.witness(self.fixed,gain)
        pending, outside = [],[]
        visited = 0

        def visit(code,box):
            nonlocal visited,best
            visited += 1
            x,y = box
            if y[1]-x[0] < self.spacing:
                outside.append(code)
                return
            limit = upper(box)
            if best["guaranteed_separation_J_mol"] <= self.cutoff < limit:
                trials = [(sum(x)/2,sum(y)/2), *product(x,y)]
                for a,b in trials:
                    if b-a < self.spacing:
                        continue
                    point = self.witness((a,b),gain)
                    if point["guaranteed_separation_J_mol"] > best["guaranteed_separation_J_mol"]:
                        best = point
                    if best["guaranteed_separation_J_mol"] > self.cutoff:
                        break
            heappush(pending,(-limit,code,box))

        visit("", (self.domain,self.domain))
        while best["guaranteed_separation_J_mol"] <= self.cutoff < -pending[0][0] and visited+2 <= self.plan["maximum_examined_boxes"]:
            _,code,box = heappop(pending)
            x,y = box
            axis = int(y[1]-y[0] > x[1]-x[0])
            lo,hi = box[axis]
            mid = (lo+hi)/2
            for tag,part in (("0",(lo,mid)),("1",(mid,hi))):
                visit(code+tag, (part,y) if axis == 0 else (x,part))
        lo,hi = best["guaranteed_separation_J_mol"],-pending[0][0]
        need(lo <= hi, "ordered calorimeter gain certificate")
        return {"decision": "supported" if lo > self.cutoff else "excluded" if hi <= self.cutoff else "unresolved",
                "witness": best, "separation_J_mol_bounds": [lo,hi], "boxes_examined": visited,
                "terminal_upper_bounds_J_mol": {code:-neg for neg,code,_ in pending}, "spacing_excluded": sorted(outside)}

    def frontier(self):
        step = Q(self.plan["gain_halfwidth_grid_step"])
        need((1/step).denominator == 1 and 0 < step < 1, "exact gain halfwidth grid")
        end = int(1/step)
        lo,hi = 0,end
        while hi-lo > 1:
            mid = (lo+hi)//2
            if self.witness(self.fixed,mid*step)["guaranteed_separation_J_mol"] > self.cutoff:
                lo = mid
            else:
                hi = mid
        fixed = [lo*step,hi*step]
        tested = {}

        def at(i):
            gamma = str(i*step)
            if gamma not in tested:
                tested[gamma] = self.cover(i*step)
            return tested[gamma]["decision"]

        hi = end
        need(at(lo) == "supported" and at(hi) == "excluded", "certified gain frontier endpoints")
        while hi-lo > 1:
            mid = (lo+hi)//2
            label = at(mid)
            if label == "supported":
                lo = mid
            elif label == "excluded":
                hi = mid
            else:
                left = mid-1 if at(mid-1) == "supported" else lo
                right = mid+1 if at(mid+1) == "excluded" else hi
                if (left,right) == (lo,hi):
                    break
                lo,hi = left,right
        return {"fixed_witness_supported_and_uncertified": fixed, "supported_and_excluded_gain_halfwidth": [lo*step,hi*step],
                "status": "adjacent_grid" if hi-lo == 1 else "wider_bracket", "tested": tested}


def build(plan, prior, factor, delta, fit, laws, before, marker):
    curves = heat_curves(before["inputs"])
    fronts = {r: Design(plan,prior,curves,Q(r)).frontier() for r in plan["composition_halfwidths"]}
    return marker | {"frontiers": fronts}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh calorimeter gain study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned calorimeter gain method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first,marker)
        claim(RESULT,build(*inputs,marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned calorimeter gain result")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == RESULT.read_bytes(), "byte-identical calorimeter gain replay")
        print(args.study_sha256)
    else:
        from audit_gain import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(RESULT),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
