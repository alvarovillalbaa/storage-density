"""Verify the derivative covers and global quartic witness independently."""

from fractions import Fraction as Q
from functools import lru_cache

from audit import differences, ln, necessary
from study import Interval as I, need


@lru_cache(maxsize=16384)
def dd(a, b, reflected):
    """Build the Hermite differences from endpoint function values."""
    h = I(b-a)
    if reflected:
        sa, sb = I(1-a)*ln(1-a), I(1-b)*ln(1-b)
        da, db = -ln(1-a)-I(1), -ln(1-b)-I(1)
        ha, hb = I(1/(2*(1-a))), I(1/(2*(1-b)))
    else:
        sa, sb = I(a)*ln(a), I(b)*ln(b)
        da, db = ln(a)+I(1), ln(b)+I(1)
        ha, hb = I(1/(2*a)), I(1/(2*b))
    chord = (sb-sa)/h
    front, back = (chord-da)/h, (db-chord)/h
    central = (back-front)/h
    left, right = (front-ha)/h, (hb-back)/h
    return central, left, (central-left)/h, (right-central)/h


def derivatives(left, right):
    a0,a1 = left
    b0,b1 = right
    u0,u1 = dd(a0,b0,False),dd(a1,b1,False)
    v0,v1 = dd(a0,b0,True),dd(a1,b1,True)
    central = I(u0[0].lo+v0[0].lo, u1[0].hi+v1[0].hi)
    triple_left = I(u0[1].lo+v0[1].lo, u1[1].hi+v1[1].hi)
    fourth_left, fourth_right = [I(u1[j].lo+v0[j].lo, u0[j].hi+v1[j].hi) for j in (2,3)]
    return central, triple_left, fourth_left, fourth_right


def lower_gradients(box):
    a,b,c,d = [I(*r) for r in box]
    U,V,K = c-a,d-b,c-b
    S = U+V
    weight = S/I(2)+U*K/S
    p,p_left,p4a,p4b = derivatives(*box[:2])
    q,q_left,q4c,q4d = derivatives(*box[2:])
    gamma = (I(2)*p_left,p,-I(2)*q_left,-q)
    left4 = (I(2)*p4a,I(2)*p4b,I(0),I(0))
    right4 = (I(0),I(0),I(2)*q4c,I(2)*q4d)
    results = []
    for i in range(4):
        u_i = I(int(i == 2)-int(i == 0))
        v_i = I(int(i == 3)-int(i == 1))
        k_i = I(int(i == 2)-int(i == 1))
        s_i = u_i+v_i
        weight_i = s_i/I(2)+(u_i*K+U*k_i)/S-U*K*s_i/(S*S)
        deriv = gamma[i]+(I(2)*u_i+v_i)*p+weight_i*(q-p)+(I(2)*U+V-weight)*left4[i]+weight*right4[i]
        results.append(deriv.lo)
    return results


def audit_cover(plan, outer, axes, item):
    leaves = item["leaves"]
    pending = set(item["pending"])
    need(pending.isdisjoint(leaves), "finished and pending regions differ")
    all_leaves = pending | set(leaves)
    internal = {path[:i] for path in all_leaves for i in range(len(path))}
    tree = all_leaves | internal
    need("" in tree and not (all_leaves & internal)
         and all(p+"0" in tree and p+"1" in tree for p in internal), "complete disjoint binary box cover")
    need(item["visited"] == len(internal)+len(leaves) <= plan["maximum_boxes_per_cover"], "registered box count")
    accepted = 0
    checked_lower = {k: [] for k in axes}
    for path, recorded in leaves.items():
        need(len(path) <= plan["maximum_box_depth"] and set(path) <= {"0","1"}, "registered split encoding")
        box = list(outer)
        for choice in path:
            axis = max(range(4), key=lambda k: box[k][1]-box[k][0])
            lo,hi = box[axis]
            midpoint = (lo+hi)/2
            box[axis] = (lo,midpoint) if choice == "0" else (midpoint,hi)
        computed = lower_gradients(tuple(box))
        proof = list(map(Q,recorded))
        need(len(proof) == len(axes) and all(floor <= computed[k] for k, floor in zip(axes, proof, strict=True)),
             "independent derivative lower bound")
        if all(x > 0 for x in proof):
            accepted += 1
            for k, floor in zip(axes,proof,strict=True):
                checked_lower[k].append(floor)
        else:
            need(len(path) == plan["maximum_box_depth"], "terminal unresolved region")
    need(item["unresolved"] == len(all_leaves)-accepted, "complete derivative census")
    return {"positive_leaves": accepted, "unresolved": item["unresolved"],
            "minimum_derivative_lower": {k:min(values) for k,values in checked_lower.items() if values}}


def audit_witness(points, interval, witness):
    low, high = map(Q,interval)
    cell = tuple((x-high,x-low) for x in points)
    a,b,c,d = (I(*r) for r in cell)
    p,dp = differences(cell,0)
    _,dq = differences(cell,2)
    p4 = (dp-dq)/(I(2)*(c+d-a-b))
    p3 = -dp-I(2)*(a+b)*p4
    p2 = -p-(I(2)*a+b)*p3-(I(3)*a*a+I(2)*a*b+b*b)*p4
    for saved, recomputed in zip(witness["coefficients_p2_through_p4"], (p2,p3,p4), strict=True):
        lo,hi = map(Q,saved)
        need(max(lo,recomputed.lo) <= min(hi,recomputed.hi), "independent coefficient overlap")
    signs = []
    for saved, x in zip(witness["curvature_intervals"],(a,(a+b)/I(2),b,c,(c+d)/I(2),d),strict=True):
        lo,hi = map(Q,saved)
        value = I(1)/(x*(I(1)-x))+I(2)*p2+I(6)*p3*x+I(12)*p4*x*x
        need(max(lo,value.lo) <= min(hi,value.hi), "independent curvature overlap")
        signs.append(1 if lo > 0 and value.lo > 0 else -1 if hi < 0 and value.hi < 0 else 0)
    need(witness["global_two_gap_envelope"] == (signs == [1,-1,1,1,-1,1]), "global convex-envelope signs")
    return signs


def audit(plan, points, tolerances, outcome, marker):
    need(all(outcome[k] == v for k,v in marker.items()), "study identity")
    r0,r1 = map(Q,plan["radius_search"])
    need(r0 == max(map(Q,tolerances)), "same larger reading tolerance")
    need(set(outcome["covers"]) == {"cube","swept_face"}, "complete cover roster")
    covers = {
        "cube": audit_cover(plan, tuple((p-r1,p+r1) for p in points), (0,2,3), outcome["covers"]["cube"]),
        "swept_face": audit_cover(plan, tuple((p-r1,p+r1 if i == 1 else p-r0)
                                             for i,p in enumerate(points)), (1,), outcome["covers"]["swept_face"]),
    }
    if outcome["status"] == "derivative_unresolved":
        need(any(v["unresolved"] for v in covers.values()), "unresolved derivative stage")
        return {"status": "PASS", "derivative_covers": covers, "study_status": outcome["status"]}
    need(all(not v["unresolved"] for v in covers.values()), "established corner minimization")

    def check_residual(r, record):
        cell = tuple((p-r,p-r) for p in points)
        lower,upper = map(Q,record)
        v = necessary(cell)
        need(lower <= v.lo <= v.hi <= upper, "independent residual in reported enclosure")
        return lower,upper

    first, last = [check_residual(r, v) for r,v in zip((r0,r1),outcome["registered_corner_residuals"],strict=True)]
    if outcome["status"] == "initial_signs_unresolved":
        need(not first[0] > 0 > last[1], "initial sign ambiguity")
        return {"status": "PASS", "derivative_covers": covers, "study_status": outcome["status"]}
    need(outcome["status"] == "root_bracketed" and first[0] > 0 > last[1], "registered radius signs")
    a,b = map(Q,outcome["radius_interval"])
    need(r0 <= a < b <= r1 and b-a == (r1-r0)/(2**outcome["bisections"]), "nested bisection")
    below,above = [check_residual(r,v) for r,v in zip((a,b),outcome["root_sign_intervals"],strict=True)]
    need(below[0] > 0 > above[1], "strict root signs")
    signs = audit_witness(points,outcome["radius_interval"],outcome["witness"])
    return {"status": "PASS", "derivative_covers": covers, "study_status": outcome["status"],
            "bracket_width": b-a, "target_width_met": b-a <= Q(plan["root_max_width"]),
            "curvature_signs": signs}
