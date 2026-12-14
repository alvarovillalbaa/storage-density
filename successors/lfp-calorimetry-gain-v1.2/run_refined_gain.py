"""Recheck unresolved gain thresholds with certified tighter coexistence contacts."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-calorimetry-gain-v1.1")
RECEIPT = OWNER / "docs/results/2026/12-04/lfp-calorimetry-gain-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_bounded_gain as parent
from audit_quartic_entropy import decimal_log
from run_gain import Design, I, claim, digest, enclosure, encode, heat_curves, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["bounded_gain_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified bounded gain baseline")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)):pin}
    for path,want in sources.items():
        src = OWNER / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want, "confined pinned gain inputs")
    inherited,inputs,previous = parent.bind()
    need(read(parent.FREEZE) == previous and digest(parent.FREEZE) == receipt["freeze_sha256"] and
         digest(parent.RESULT) == receipt["study_sha256"], "same certified prior frontiers")
    files = ("README.md", "protocol.json", "run_refined_gain.py", "audit_refined_gain.py")
    method = {"study":plan["study"], "source_sha256":sources, "files_sha256":{n:digest(HERE/n) for n in files}}
    return inherited | plan, *inputs, read(parent.RESULT), method


def poly_value(poly, x):
    return sum((I(x**j)*a for j,a in enumerate(poly)), I(0))


def sign_bracket(test, span, iterations):
    lo,hi = span
    need(test(lo).hi < 0 < test(hi).lo, "stationary root bracket in the certified outer region")
    for _ in range(iterations):
        mid = (lo+hi)/2
        value = test(mid)
        if value.hi < 0:
            lo = mid
        elif value.lo > 0:
            hi = mid
        else:
            lm,rm = (lo+mid)/2,(mid+hi)/2
            tightened = lm if test(lm).hi < 0 else lo, rm if test(rm).lo > 0 else hi
            if tightened == (lo,hi):
                break
            lo,hi = tightened
    return lo,hi


def tighten_tangent(plan, polynomial, normalized_temperature, earlier):
    ln = lru_cache(maxsize=16384)(decimal_log)
    outer = [(Q(a[0]),Q(b[1])) for a,b in zip(earlier[0]["roots"],earlier[1]["roots"],strict=True)]
    initial_lo,initial_hi = (Q(row["slope"]) for row in earlier)
    deriv = [I(k)*a for k,a in enumerate(polynomial) if k]

    @lru_cache(maxsize=16384)
    def slope(x):
        return I(normalized_temperature)*(ln(x)-ln(1-x))+poly_value(deriv,x)

    def mix(x):
        return I(x)*ln(x)+I(1-x)*ln(1-x)

    def trial(value, searches):
        def tilted_slope(x):
            return slope(x)-I(value)

        roots = [sign_bracket(tilted_slope, pair, plan["stationary_root_rounds"]) for pair in searches]
        x,y = (sum(pair)/2 for pair in roots)
        excess = sum((I(y**k-x**k)*v for k,v in enumerate(polynomial)), I(0))
        central = I(normalized_temperature)*(mix(y)-mix(x))+excess-I(value*(y-x))
        error = sum((b-a)/2*max(abs(v) for x in (a,b) for v in tilted_slope(x).bounds()) for a,b in roots)
        return {"slope":value, "roots":roots, "right_minus_left":(central+I(-error,error)).bounds()}

    low,high = trial(initial_lo,outer),trial(initial_hi,outer)
    need(low["right_minus_left"][0] > 0 > high["right_minus_left"][1], "retained tilt endpoint signs")
    for _ in range(plan["tangent_refinement_rounds"]):
        searches = [(a[0],b[1]) for a,b in zip(low["roots"],high["roots"],strict=True)]
        left,right = low["slope"],high["slope"]
        center = trial((left+right)/2,searches)
        a,b = center["right_minus_left"]
        if a > 0:
            low = center
        elif b < 0:
            high = center
        else:
            lq,rq = [trial(left+Q(i,4)*(right-left),searches) for i in (1,3)]
            candidates = [low,lq,rq,high]
            new_low = max((x for x in candidates if x["right_minus_left"][0] > 0),key=lambda x:x["slope"])
            new_high = min((x for x in candidates if x["right_minus_left"][1] < 0),key=lambda x:x["slope"])
            if (new_low,new_high) == (low,high):
                break
            low,high = new_low,new_high
    return low,high


def refine_laws(plan, factor, delta, fit, laws, source):
    base = [I(0),I(0),*(I(*span) for span in fit["coefficients"]),I(0)]
    rows = {}
    for law,model in laws.items():
        entropy = [Q(0),Q(0),*(Q(v)/(k*(k-1)) for k,v in enumerate(model["excess_curvature"],2))]
        norm = [x+I(delta*s) for x,s in zip(base,entropy,strict=True)]
        heat = [I(factor)*(x-I(s)) for x,s in zip(base,entropy,strict=True)]
        old = source[law]
        lo,hi = tighten_tangent(plan,norm,1+delta,old["refined_tangent"])
        a,b = [(left[0],right[1]) for left,right in zip(lo["roots"],hi["roots"],strict=True)]
        need(all(Q(x) <= c < d <= Q(y) for (x,y),(c,d) in zip(old["contacts"],(a,b),strict=True)), "refined contacts nested in the prior certificate")
        second = [I(k*(k-1))*v for k,v in enumerate(heat) if k>=2]
        need(enclosure(second,a[0],b[1]).hi < 0,"strict enthalpy concavity over the contacts")

        def chord(x,y):
            return sum((I((y**k-x**k)/(y-x))*v for k,v in enumerate(heat) if k), I(0))

        slope = chord(a[1],b[1]).lo,chord(a[0],b[0]).hi
        rows[law] = {"contacts":[a,b], "refined_tangent":[lo,hi], "enthalpy_slope_J_mol":slope,
                     "enthalpy_power_coefficients_J_mol":[v.bounds() for v in heat]}
    return rows


class CorrelatedDesign(Design):
    def bounds(self, pair):
        x,y = pair
        r = self.radius
        result = super().bounds(pair)
        for law,(poly,slope_radius) in self.curves.items():
            deriv = [I(k)*v for k,v in enumerate(poly) if k]

            def monotone_ends(center):
                low,high = center-r,center+r
                if r == 0 or poly_value(deriv,high).lo > slope_radius:
                    return low,high
                if poly_value(deriv,low).hi < -slope_radius:
                    return high,low
                return None

            left,right = monotone_ends(x),monotone_ends(y)
            if left is None or right is None:
                continue

            def diff(a,b):
                return sum((I(b**k-a**k)*v for k,v in enumerate(poly)),I(0))+I(-slope_radius,slope_radius)*I(b-a)

            tighter = I(diff(left[1],right[0]).lo,diff(left[0],right[1]).hi)
            result[law] = I(max(result[law].lo,tighter.lo),min(result[law].hi,tighter.hi))
        return result


def build(plan, prior, factor, delta, fit, laws, source, before, marker):
    rows = refine_laws(plan,factor,delta,fit,laws,source["inputs"])
    curves = heat_curves(rows)
    decisions = {}
    for radius,gain in plan["registered_probes"].items():
        old = before["frontiers"][radius]
        r,g = Q(radius),Q(gain)
        need(old["tested"][str(g)]["decision"] == "unresolved", "previously unresolved gain midpoint")
        comparison = CorrelatedDesign(plan,prior,curves,r).cover(g)
        low,high = map(Q,old["supported_and_excluded_gain_halfwidth"])
        label = comparison["decision"]
        updated = [g if label=="supported" else low, g if label=="excluded" else high]
        decisions[radius] = {"gain_halfwidth":g, "comparison":comparison, "supported_and_excluded_gain_halfwidth":updated}
    return marker | {"inputs":rows, "midpoint_probes":decisions}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    options = cli.parse_args()
    *inputs,method = bind()
    if options.action == "seal":
        need(not RESULT.parent.exists(), "fresh refined calorimeter gain study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == options.freeze_sha256, "pinned refined gain method")
    marker = {"study":method["study"], "freeze_sha256":options.freeze_sha256}
    attempt = RESULT.with_name("first-attempt.json")
    if options.action == "capture":
        RESULT.parent.mkdir()
        claim(attempt,marker)
        claim(RESULT,build(*inputs,marker))
        print(digest(RESULT))
        return
    need(read(attempt) == marker and digest(RESULT) == options.study_sha256, "pinned refined gain result")
    if options.action == "replay":
        need(encode(build(*inputs,marker)) == RESULT.read_bytes(), "byte-identical refined gain replay")
        print(options.study_sha256)
    else:
        from audit_refined_gain import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(RESULT),marker) | {"study_sha256":options.study_sha256}))


if __name__ == "__main__":
    main()
