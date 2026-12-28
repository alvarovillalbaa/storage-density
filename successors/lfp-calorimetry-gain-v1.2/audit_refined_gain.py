"""Validate refined tangent signs and the three gain-boundary certificates."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product

from audit_calorimetry import bernstein, reconstructed_inputs, score
from audit_gain import Recheck
from binodal import logarithm
from run_refined_gain import I, need


def checked_tangent(poly, temperature, old, recorded):
    ln = logarithm(48,34)
    input_slopes = [Q(t["slope"]) for t in old["refined_tangent"]]
    slopes = [Q(t["slope"]) for t in recorded["refined_tangent"]]
    need(input_slopes[0] <= slopes[0] < slopes[1] <= input_slopes[1], "new tilt bracket inside prior certified bracket")
    old_contacts = [tuple(map(Q,b)) for b in old["contacts"]]
    deriv = [tuple(k*v for v in column) for k,column in enumerate(poly) if k]

    def mix(x):
        return I(x)*ln(x)+I(1-x)*ln(1-x)

    def slope(x):
        return I(temperature)*(ln(x)-ln(1-x))+I(*bernstein(deriv,x,x))

    ends = []
    for sign, record in zip((1,-1),recorded["refined_tangent"],strict=True):
        s = Q(record["slope"])
        roots = [tuple(map(Q,r)) for r in record["roots"]]
        for (lo,hi),(a,b) in zip(roots,old_contacts,strict=True):
            need(a <= lo < hi <= b and slope(lo).hi < s < slope(hi).lo, "stationary brackets inside the verified convex basins")
        x,y = (sum(r)/2 for r in roots)
        center = I(temperature)*(mix(y)-mix(x))-I(s*(y-x))
        for k,row in enumerate(poly):
            center += I(*sorted(a*(y**k-x**k) for a in row))
        # A convex function lies above its tangent at each stationary bracket's midpoint.
        cuts = []
        for (lo,hi),m in zip(roots,(x,y),strict=True):
            derivative = slope(m)-I(s)
            cuts.append(min(a*b for a,b in product(derivative.bounds(),(lo-m,hi-m))))
        certified = center.lo+cuts[1],center.hi-cuts[0]
        a,b = map(Q,record["right_minus_left"])
        need((certified[0] > 0 and a > 0) if sign > 0 else (certified[1] < 0 and b < 0), "independent refined tilt energy sign")
        ends.append(roots)
    return [(lo[0],hi[1]) for lo,hi in zip(*ends,strict=True)]


def checked_curves(prior, factor, delta, fit, laws, source, reported):
    reconstructed_inputs(prior,factor,delta,fit,laws,source)
    need(reported.keys() == laws.keys(), "same full heat law roster")
    p = [(Q(0),Q(0)),(Q(0),Q(0)),*[tuple(map(Q,j)) for j in fit["coefficients"]],(Q(0),Q(0))]
    refined = {}
    bounds = []
    for law,model in laws.items():
        entropy = [Q(0),Q(0),*(Q(v)/(k*(k-1)) for k,v in enumerate(model["excess_curvature"],2))]
        free = [tuple(v+delta*c for v in row) for row,c in zip(p,entropy,strict=True)]
        heat = [tuple(factor*(v-c) for v in row) for row,c in zip(p,entropy,strict=True)]
        item = reported[law]
        points = checked_tangent(free,1+delta,source[law],item)
        need(points == [tuple(map(Q,a)) for a in item["contacts"]], "refined contact endpoints match the verified tilt brackets")
        second = [tuple(v*k*(k-1) for v in column) for k,column in enumerate(heat) if k>=2]
        need(bernstein(second,points[0][0],points[1][1])[1] < 0, "strict concavity and decreasing chord slope at both contacts")
        slope = []
        for side in (0,1):
            x,y = (span[1-side] for span in points)
            slope.append(sum(pair[side]*sum(y**i*x**(k-1-i) for i in range(k)) for k,pair in enumerate(heat) if k))
        need(slope == list(map(Q,item["enthalpy_slope_J_mol"])) and
             heat == [tuple(map(Q,h)) for h in item["enthalpy_power_coefficients_J_mol"]], "independently reconstructed refined heat law")
        a,b = map(Q,source[law]["enthalpy_slope_J_mol"])
        need(a <= slope[0] <= slope[1] <= b and slope[1]-slope[0] < b-a, "nested enthalpy chord slope intervals")
        bounds.append((slope[1]-slope[0])/(b-a))
        heat[1] = tuple(v-sum(slope)/2 for v in heat[1])
        refined[law] = tuple(heat),(slope[1]-slope[0])/2
    return refined,max(bounds)


class CorrelatedRecheck(Recheck):
    def point(self, x, y, gain):
        actual,_,_ = super().point(x,y,gain)
        radius = self.radius
        for law,(poly,uncertainty) in self.polys.items():
            deriv = [tuple(k*v for v in row) for k,row in enumerate(poly) if k]

            def endpoints(z):
                a,b = z-radius,z+radius
                if a == b or bernstein(deriv,b,b)[0] > uncertainty:
                    return a,b
                if bernstein(deriv,a,a)[1] < -uncertainty:
                    return b,a
                return None

            x_ends,y_ends = endpoints(x),endpoints(y)
            if x_ends is None or y_ends is None:
                continue
            tied = []
            for side,(a,b) in enumerate(zip(reversed(x_ends),y_ends,strict=True)):
                total = sum(sorted(v*(b**j-a**j) for v in interval)[side] for j,interval in enumerate(poly))
                tied.append(total+(2*side-1)*uncertainty*(b-a))
            a,b = actual[law]
            actual[law] = max(a,tied[0]),min(b,tied[1])
        readings = {}
        for law,bounds in actual.items():
            scaled = [v*g for v,g in product(bounds,(1-gain,1+gain))]
            readings[law] = min(scaled),max(scaled)
        return actual,readings,score(readings,self.target)


def audit(plan, prior, factor, delta, fit, laws, source, before, saved, marker):
    need(all(saved[k] == v for k,v in marker.items()), "same frozen refinement marker")
    curves,fraction = checked_curves(prior,factor,delta,fit,laws,source["inputs"],saved["inputs"])
    probes = saved["midpoint_probes"]
    need(probes.keys() == plan["registered_probes"].keys() == before["frontiers"].keys(), "complete previously undecided bracket roster")
    counts = Counter()
    for radius,row in probes.items():
        g = Q(row["gain_halfwidth"])
        old = before["frontiers"][radius]
        a,b = map(Q,old["supported_and_excluded_gain_halfwidth"])
        need(g == Q(plan["registered_probes"][radius]) == (a+b)/2 and
             old["tested"][str(g)]["decision"] == "unresolved", "only prior undecided gain midpoints retested")
        checker = CorrelatedRecheck(plan,prior,curves,Q(radius))
        decision,leaves = checker.comparison(g,row["comparison"],plan["maximum_examined_boxes"])
        expected = [g if decision=="supported" else a,g if decision=="excluded" else b]
        need(list(map(Q,row["supported_and_excluded_gain_halfwidth"])) == expected, "certified adjacent gain bracket centered on unchanged data")
        counts[decision] += 1
        counts["rectangle_leaves"] += leaves
    return {"status":"PASS", "laws_checked":len(curves), "refined_tangent_endpoints_checked":2*len(curves),
            "maximum_new_to_old_slope_width":fraction, "counts":dict(counts)}
