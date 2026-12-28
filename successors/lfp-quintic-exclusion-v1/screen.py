"""Screen continuous apex pairs using exact optimistic thermal polygons."""

from fractions import Fraction as Q

from family import mean_value
from interval import Bound as B, SCALE, ZERO


def line_at(line, point):
    a, b, c = line
    x, y = point
    return a * x + b * y + c


def clip(vertices, line):
    if not vertices:
        return []
    out = []
    previous = vertices[-1]
    before = line_at(line, previous)
    for current in vertices:
        after = line_at(line, current)
        if (before < 0 < after) or (after < 0 < before):
            crossing = tuple((before * b - after * a) / (before - after)
                             for a, b in zip(previous, current, strict=True))
            out.append(crossing)
        if after >= 0:
            out.append(current)
        previous, before = current, after
    return out


def floor_on(vertices, parts):
    l, r, k = parts
    pessimistic = l.lo, r.hi, k.lo
    return min(line_at(pessimistic, p) for p in vertices)


def halve(domain):
    a, b = domain
    mid = (a + b) / 2
    return (a, mid), (mid, b)


class ApexBox:
    def __init__(self, family, box, left_range, right_range):
        x, y = box
        xmid, ymid = sum(x) / 2, sum(y) / 2
        self.family = family
        self.center = family.on(B(xmid), B(ymid))
        self.whole = family.on(B(*x), B(*y))
        self.deviation = B(*x) - B(xmid), B(*y) - B(ymid)
        l, h = left_range
        p, q = right_range
        self.thermal_box = [(l, p), (h, p), (h, q), (l, q)]

    def curvature(self, z):
        center = self.center.curvature(z)[0]
        natural, derivatives = self.whole.curvature(z)
        mean = mean_value(center, derivatives, self.deviation)
        return tuple(v.intersect(w) for v, w in zip(natural, mean, strict=True))

    def possible(self, probes):
        polygon = self.thermal_box
        for z in probes:
            l, r, base = self.curvature(z)
            warm = base - self.family.reference(z)
            polygon = clip(polygon, (l.hi, r.lo, warm.hi))
            if not polygon:
                break
        return polygon

    def tangent_floor(self, a, b, vertices, subdivide):
        pending = [(a, 0)]
        lower = None
        visits = 0
        while pending:
            domain, depth = pending.pop()
            visits += 1
            mid = sum(domain) / 2
            at_mid = self.center.tangent(mid, b)
            prime = self.whole.tangent_gradients(domain, b)
            mid_floor = floor_on(vertices, mean_value(at_mid, prime[:2], self.deviation))
            if mid_floor <= 0:
                return None, visits
            radius = (domain[1] - domain[0]) / 2
            lower_bound = floor_on(vertices, mean_value(at_mid, prime, (*self.deviation, B(-radius, radius))))
            if lower_bound > 0:
                lower = lower_bound if lower is None else min(lower, lower_bound)
            elif depth == subdivide:
                return None, visits
            else:
                pending.extend((child, depth + 1) for child in halve(domain))
        return lower / SCALE, visits

    def curvature_floor(self, b, vertices, subdivide):
        pending = [(b, 0)]
        lower = None
        visits = 0
        while pending:
            domain, depth = pending.pop()
            visits += 1
            estimate = floor_on(vertices, self.curvature(B(*domain)))
            if estimate > 0:
                lower = estimate if lower is None else min(lower, estimate)
            elif depth == subdivide:
                return None, visits
            else:
                pending.extend((child, depth + 1) for child in halve(domain))
        return lower / SCALE, visits


def outward(value, denominator):
    return Q((value * denominator).__floor__(), denominator)


def run_cover(family, domain, plan, *, reversed_probes=False):
    options = plan["settings"]
    a, b = [tuple(map(Q, span)) for span in plan["figure6_holdout"]["li_poor_contacts"]]
    ref = Q(plan["reference_temperature_C"])
    delta = Q(plan["figure6_holdout"]["temperature_C"]) - ref
    temperatures = plan["source"]["apex_temperature_C"]
    left, right = [tuple(1 - delta / (Q(t) - ref) for t in temperatures[side]) for side in ("left", "right")]
    if not (0 < left[0] < left[1] and right[0] < right[1] < 0):
        raise ValueError("the optimistic thermal bounds require fixed, opposite signs")
    probes = [B(Q(s)) for s in options["warming_probes"]]
    if reversed_probes:
        probes.reverse()
    todo = [((), domain)]
    visited = 0
    left_cells = 0
    right_cells = 0
    reasons = {"warming": 0, "tangent": 0}
    minimum_tangent = None
    minimum_curvature = None
    coverage = Q(0)
    unresolved = []
    while todo and visited < options["apex_cell_budget"]:
        tag, box = todo.pop()
        visited += 1
        envelope = ApexBox(family, box, left, right)
        thermal = envelope.possible(probes)
        if not thermal:
            reasons["warming"] += 1
            coverage += Q(1, 1 << len(tag))
            continue
        tangent, count = envelope.tangent_floor(a, b[0], thermal, options["left_subdivision_depth"])
        left_cells += count
        if tangent is not None:
            convex, count = envelope.curvature_floor(b, thermal, options["right_subdivision_depth"])
            right_cells += count
            if convex is not None:
                reasons["tangent"] += 1
                coverage += Q(1, 1 << len(tag))
                minimum_tangent = tangent if minimum_tangent is None else min(minimum_tangent, tangent)
                minimum_curvature = convex if minimum_curvature is None else min(minimum_curvature, convex)
                continue
        if len(tag) == options["apex_subdivision_depth"]:
            unresolved.append((tag, box))
        else:
            axis = len(tag) % 2
            for bit, child in enumerate(halve(box[axis])):
                children = list(box)
                children[axis] = child
                todo.append((tag + (bit,), tuple(children)))
    unresolved.extend(todo)
    pending = sum((Q(1, 1 << len(tag)) for tag, _ in unresolved), Q(0))
    if coverage + pending != 1:
        raise ValueError("complete partition of the apex rectangle")
    denominator = options["report_denominator"]
    return {"status": "excluded" if not unresolved else "unresolved", "visits": visited,
            "excluded_fraction_of_apex_rectangle": coverage, "pruning_counts": reasons,
            "contact_subcells_tested": [left_cells, right_cells],
            "minimum_tangent_remainder": None if minimum_tangent is None else outward(minimum_tangent, denominator),
            "minimum_upper_band_curvature": None if minimum_curvature is None else outward(minimum_curvature, denominator),
            "unresolved": [{"path": "".join(map(str, tag)), "apex_box": box}
                           for tag, box in sorted(unresolved)]}
