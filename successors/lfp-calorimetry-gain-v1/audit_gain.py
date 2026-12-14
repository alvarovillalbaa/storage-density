"""Reconstruct the thermodynamics and audit signed gain rectangle bounds."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb

from audit_calorimetry import bernstein, decode, reconstructed_inputs, score
from run_gain import need


class Recheck:
    def __init__(self, plan, prior, polys, radius):
        self.domain = tuple(map(Q, prior["nominal_composition_domain"]))
        self.spacing = Q(prior["minimum_nominal_pair_spacing"])
        self.target, self.alternatives = prior["target_law"], prior["alternative_laws"]
        self.fixed = tuple(map(Q, plan["nominal_witness_pair"]))
        self.cutoff = 4*Q(plan["independent_heat_error_per_read_J_mol"])
        self.radius = radius
        self.polys = polys

        @lru_cache(maxsize=16384)
        def heat(law, x):
            return bernstein(self.polys[law][0], x-radius, x+radius)

        @lru_cache(maxsize=32)
        def shifted(law, u):
            poly = self.polys[law][0]
            result = []
            for k in range(len(poly)):
                terms = [sorted(v*comb(j,k)*u**(j-k) for v in poly[j]) for j in range(k,len(poly))]
                result.append(tuple(sum(column) for column in zip(*terms,strict=True)))
            return result

        self.heat,self.shifted = heat,shifted

    def point(self, x, y, gain):
        need(self.domain[0] <= x < y <= self.domain[1] and y-x >= self.spacing, "registered feasible composition pair")
        true,detected = {},{}
        for law,(_,slope) in self.polys.items():
            a,b = self.heat(law,x)
            c,d = self.heat(law,y)
            pad = slope*(y-x+2*self.radius)
            true[law] = (c-b-pad,d-a+pad)
            corners = [u*g for u,g in product(true[law],(1-gain,1+gain))]
            detected[law] = min(corners),max(corners)
        return true,detected,score(detected,self.target)

    def comparison(self, gain, recorded, budget):
        target = self.target
        endpoints = sorted({1-gain,1+gain})
        corners = sorted({-self.radius,self.radius})

        @lru_cache(maxsize=8192)
        def signed(law, span, gt, ga):
            intervals = []
            for r,s in product(corners,repeat=2):
                pol = [(gt*a-ga*d,gt*b-ga*c) for (a,b),(c,d) in zip(self.shifted(target,r),self.shifted(law,s),strict=True)]
                intervals.append(bernstein(pol,*span))
            return max(lo for lo,_ in intervals),min(hi for _,hi in intervals)

        witness = recorded["witness"]
        actual,indicated,by_law = self.point(*map(Q,witness["composition_pair"]),gain)
        need(actual == {k:tuple(map(Q,v)) for k,v in witness["thermodynamic_J_mol"].items()}
             and indicated == {k:tuple(map(Q,v)) for k,v in witness["indicated_before_residual_J_mol"].items()}
             and by_law == {k:Q(v) for k,v in witness["separation_by_alternative_J_mol"].items()}
             and min(by_law.values()) == Q(witness["guaranteed_separation_J_mol"]), "same calibrated witness intervals and separation")
        excluded = recorded["spacing_excluded"]
        leaves = recorded["terminal_upper_bounds_J_mol"]
        paths = sorted([*leaves,*excluded])
        need(paths and all(set(p) <= {"0","1"} for p in paths)
             and all(not b.startswith(a) for a,b in zip(paths,paths[1:]))
             and sum(Q(1,2**len(p)) for p in paths) == 1, "complete gain-certificate rectangle cover")
        need(recorded["boxes_examined"] == 2*len(paths)-1 <= budget, "registered gain rectangle budget")
        for bit_path in excluded:
            x,y = decode(bit_path,self.domain)
            need(y[1]-x[0] < self.spacing, "separation-infeasible rectangle")
        for bit_path,bound in leaves.items():
            x,y = decode(bit_path,self.domain)
            width = y[1]-x[0]
            need(width >= self.spacing, "in-domain gain rectangle")
            bounds = []
            for other in self.alternatives:
                signed_low,signed_high = [],[]
                for gt,ga in product(endpoints,repeat=2):
                    a,b = signed(other,x,gt,ga)
                    c,d = signed(other,y,gt,ga)
                    pad = (gt*self.polys[target][1]+ga*self.polys[other][1])*(width+2*self.radius)
                    signed_low.append(b-c+pad)
                    signed_high.append(d-a+pad)
                bounds.append(max(0,min(signed_low),min(signed_high)))
            need(min(bounds) == Q(bound), "independent gained rectangle bound")
        lo,hi = min(by_law.values()),max(map(Q,leaves.values()))
        need([lo,hi] == list(map(Q,recorded["separation_J_mol_bounds"])) and lo <= hi, "global lower and upper gain-certificate bounds")
        label = "supported" if lo > self.cutoff else "excluded" if hi <= self.cutoff else "unresolved"
        need(recorded["decision"] == label, "same exact gain decision")
        return label,len(paths)


def audit(plan, prior, factor, delta, fit, laws, before, saved, marker):
    need(all(saved[k] == v for k,v in marker.items()), "same pinned calorimeter gain study")
    polys = reconstructed_inputs(prior,factor,delta,fit,laws,before["inputs"])
    fronts = saved["frontiers"]
    need(set(fronts) == set(plan["composition_halfwidths"]), "complete registered composition halfwidths")
    step = Q(plan["gain_halfwidth_grid_step"])
    counts = Counter()
    for radius,out in fronts.items():
        width = Q(radius)
        need(0 <= width <= Q(prior["composition_frontier"]["radius_bounds"][1]), "certified common two-phase span")
        check = Recheck(plan,prior,polys,width)
        f,s = map(Q,out["fixed_witness_supported_and_uncertified"])
        need(s-f == step and 0 <= f < s <= 1 and (f/step).denominator == 1, "adjacent fixed witness grid points")
        lower = min(check.point(*check.fixed,f)[2].values())
        upper = min(check.point(*check.fixed,s)[2].values())
        need(lower > check.cutoff >= upper, "fixed pair certificate ends on the registered gain grid")
        decisions = {"supported":[], "excluded":[], "unresolved":[]}
        for raw_gamma,comparison in out["tested"].items():
            gain = Q(raw_gamma)
            need(0 <= gain <= 1 and (gain/step).denominator == 1, "tested gain on the registered grid")
            label,leaves = check.comparison(gain,comparison,plan["maximum_examined_boxes"])
            decisions[label].append(gain)
            counts["tested_gain_levels"] += 1
            counts["rectangle_leaves"] += leaves
        a,b = map(Q,out["supported_and_excluded_gain_halfwidth"])
        need(a == max(decisions["supported"]) < min(decisions["excluded"]) == b and a >= f, "strongest verified gain bracket")
        need(out["status"] == ("adjacent_grid" if b-a == step else "wider_bracket"), "correct gain bracket resolution")
        counts["composition_halfwidths"] += 1
    return {"status":"PASS", "laws_checked":len(polys), "refined_tangent_endpoints_checked":2*len(polys), "counts":dict(counts)}
