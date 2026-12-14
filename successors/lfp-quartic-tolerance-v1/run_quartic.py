"""Certify a contact-displacement threshold for quartic coexistence."""

import argparse
from collections import deque
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-gap-topology-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-gap-topology-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import study as prior
from study import Interval as I, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["parent_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "accepted phase-gap proof")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in sources.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want,
             "confined verified parent bytes")
    need(digest(prior.FREEZE) == receipt["freeze_sha256"] and digest(prior.RESULT) == receipt["study_sha256"],
         "same frozen precursor")
    original = read(PARENT / "protocol.json")
    points = tuple(map(Q, original["nominal_x"]))
    names = ("README.md", "protocol.json", "run_quartic.py", "audit_quartic.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE/name) for name in names}}
    return plan, points, original["composition_tolerances"], freeze


def kernels(plan):
    n = plan["log_terms"]
    scale = 10**plan["log_decimal_places"]

    @lru_cache(maxsize=16384)
    def positive_part(a, b):
        """Orders two to four for x log(x), with both endpoint multiplicities."""
        z = (b-a)/(b+a)
        term, square, total = z, z*z, Q(0)
        for i in range(n):
            total += 2*term/(2*i+1)
            term *= square
        tail = 2*term/((2*n+1)*(1-square))
        logarithm = I(Q((total*scale).__floor__(), scale), Q(((total+tail)*scale).__ceil__(), scale))
        h = I(b-a)
        left2 = (I(b)*logarithm-h)/(h*h)
        right2 = (h-I(a)*logarithm)/(h*h)
        central3 = (I(2)*h-I(a+b)*logarithm)/(h*h*h)
        left3 = (left2-I(1/(2*a)))/h
        right3 = (I(1/(2*b))-right2)/h
        return left2, right2, central3, left3, (central3-left3)/h, (right3-central3)/h, right3

    @lru_cache(maxsize=8192)
    def point(a, b):
        ul, _, ud, ua, ual, uar, _ = positive_part(a, b)
        _, vr, vd, _, val, var, vb = positive_part(1-b, 1-a)
        return ul+vr, ud-vd, ua-vb, ual+var, uar+val

    def derivative_parts(left, right):
        a0, a1 = left
        b0, b1 = right
        low, high = point(a0, b0), point(a1, b1)
        u_low, u_high = positive_part(a0, b0), positive_part(a1, b1)
        v_low, v_high = positive_part(1-b0, 1-a0), positive_part(1-b1, 1-a1)
        return (I(low[1].lo, high[1].hi), I(low[2].lo, high[2].hi),
                I(u_high[4].lo+v_low[5].lo, u_low[4].hi+v_high[5].hi),
                I(u_high[5].lo+v_low[4].lo, u_low[5].hi+v_high[4].hi))

    def gap_enclosure(left, right):
        a0, a1 = left
        b0, b1 = right
        u0, u1 = positive_part(a0, b0), positive_part(a1, b1)
        v0, v1 = positive_part(1-b0, 1-a0), positive_part(1-b1, 1-a1)
        return I(u1[0].lo+v0[1].lo, u0[0].hi+v1[1].hi), I(point(a0,b0)[1].lo, point(a1,b1)[1].hi)

    return point, derivative_parts, gap_enclosure


def geometry(box):
    a, b, c, d = [I(*r) for r in box]
    u, v, k = c-a, d-b, c-b
    span = u+v
    t = span/I(2)+u*k/span
    return u, v, k, span, t


GRADIENT = ((-1, -1, 0, -2), (0, -1, -1, -1), (1, 1, 1, 2), (0, 1, 0, 1))


def partials(box, axes, derivative_parts):
    u, v, k, span, t = geometry(box)
    dl, ala, dla, dlb = derivative_parts(*box[:2])
    dr, arc, drc, drd = derivative_parts(*box[2:])
    direct = [I(2)*ala, dl, -I(2)*arc, -dr]
    d_left = [I(2)*dla, I(2)*dlb, I(0), I(0)]
    d_right = [I(0), I(0), I(2)*drc, I(2)*drd]
    calculated = []
    for axis in axes:
        du, ds, dk, dc = map(I, GRADIENT[axis])
        dt = ds/I(2)+(du*k+u*dk)/span-u*k*ds/(span*span)
        value = (direct[axis]+dc*dl+dt*(dr-dl)+(I(2)*u+v-t)*d_left[axis]+t*d_right[axis])
        calculated.append(value)
    return calculated


def split(box):
    axis = max(range(4), key=lambda k: box[k][1]-box[k][0])
    a, b = box[axis]
    mid = (a+b)/2
    return tuple(box[:axis]+(interval,)+box[axis+1:] for interval in ((a, mid), (mid, b)))


def cover(plan, outer, axes, derivative_parts):
    queue = deque([("", outer)])
    saved = {}
    visited = 0
    while queue and visited < plan["maximum_boxes_per_cover"]:
        tag, box = queue.popleft()
        visited += 1
        lower = [r.lo for r in partials(box, axes, derivative_parts)]
        if all(v > 0 for v in lower) or len(tag) == plan["maximum_box_depth"]:
            saved[tag] = lower
        else:
            queue.extend((tag+bit, sub) for bit, sub in zip("01", split(box), strict=True))
    pending = [tag for tag, _ in queue]
    unresolved = len(pending)+sum(any(v <= 0 for v in r) for r in saved.values())
    return {"visited": visited, "leaves": saved, "pending": pending, "unresolved": unresolved}


def cube(points, radius):
    return tuple((x-radius, x+radius) for x in points)


def swept_face(points, low, high):
    return tuple((x-high, x+high if i == 1 else x-low) for i, x in enumerate(points))


def contact_residual(points, radius, point):
    a, b, c, d = (x-radius for x in points)
    left2, left3, *_ = point(a,b)
    right2, right3, *_ = point(c,d)
    u, v, _, _, t = geometry(tuple((x, x) for x in (a,b,c,d)))
    return left2-right2+(I(2)*u+v-t)*left3+t*right3


def global_envelope(points, low, high, gap_enclosure):
    a, b, c, d = box = tuple((x-high, x-low) for x in points)
    left2, left3 = gap_enclosure(a,b)
    _, right3 = gap_enclosure(c,d)
    pa, pb, pc, pd = map(lambda span: I(*span), box)
    _, _, _, span, _ = geometry(box)
    p4 = (left3-right3)/(I(2)*span)
    p3 = -left3-I(2)*(pa+pb)*p4
    p2 = -left2-(I(2)*pa+pb)*p3-(I(3)*pa*pa+I(2)*pa*pb+pb*pb)*p4
    probes = (pa,(pa+pb)/I(2),pb,pc,(pc+pd)/I(2),pd)
    curvature = [I(1)/(x*(I(1)-x))+I(2)*p2+I(6)*x*p3+I(12)*x*x*p4 for x in probes]
    supported = all(v.hi < 0 if i in (1, 4) else v.lo > 0 for i, v in enumerate(curvature))
    return {"coefficients_p2_through_p4": [v.bounds() for v in (p2,p3,p4)],
            "curvature_intervals": [v.bounds() for v in curvature],
            "global_two_gap_envelope": supported}


def build(plan, points, stored_tolerances, marker):
    low, high = map(Q, plan["radius_search"])
    need(max(map(Q, stored_tolerances)) == low, "published larger reading tolerance")
    point, deriv, gap = kernels(plan)
    covers = {"cube": cover(plan, cube(points, high), (0,2,3), deriv),
              "swept_face": cover(plan, swept_face(points, low, high), (1,), deriv)}
    outcome = marker | {"covers": covers}
    if any(v["unresolved"] for v in covers.values()):
        return outcome | {"status": "derivative_unresolved"}
    min_lo, min_hi = contact_residual(points, low, point), contact_residual(points, high, point)
    outcome["registered_corner_residuals"] = [min_lo.bounds(), min_hi.bounds()]
    if not min_lo.lo > 0 > min_hi.hi:
        return outcome | {"status": "initial_signs_unresolved"}
    steps = 0
    while high-low > Q(plan["root_max_width"]):
        mid = (low+high)/2
        value = contact_residual(points, mid, point)
        if value.lo > 0:
            low, min_lo = mid, value
        elif value.hi < 0:
            high, min_hi = mid, value
        else:
            break
        steps += 1
    witness = global_envelope(points, low, high, gap)
    return outcome | {"status": "root_bracketed", "radius_interval": [low, high],
                      "root_sign_intervals": [min_lo.bounds(), min_hi.bounds()],
                      "bisections": steps, "witness": witness}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh quartic study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned quartic method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(*inputs, marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned quartic outcome")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == STUDY.read_bytes(), "byte-identical quartic replay")
        print(args.study_sha256)
    else:
        from audit_quartic import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(STUDY), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
