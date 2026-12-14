"""Verify exact lower contrasts and literal affine witnesses over complete shift support."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import accumulate, pairwise

from audit_pulse import SCALE, TICK_CHARGE, linear
from run_common import prior
from run_continuous import digest, load, require


def literal(context):
    _, _, static, roles = context
    records = prior.points(static, roles)
    traces = {}
    for role in roles:
        rows = records[role["name"]]
        increments = ((b[0]-a[0])*Q(a[2]+b[2], TICK_CHARGE) for a, b in pairwise(rows))
        traces[role["cell"], role["label_rate_C"]] = (
            list(accumulate(increments, initial=Q(0))), [Q(r[1], SCALE) for r in rows],
        )
    return traces


class LiteralContrast:
    def __init__(self, a, b, q0, q1, radius):
        self.traces = a, b
        self.q0, self.q1, self.radius = q0, q1, radius
        left, right = q0-radius, q1+radius
        knots = [left, right, q0+radius, q1-radius]
        for xs, _ in self.traces:
            require(xs[0] <= left < right <= xs[-1], "complete absolute source interval")
            knots.extend(xs[bisect_right(xs, left):bisect_left(xs, right)])
        self.x = sorted(set(knots))
        self.y = [self.volts(x) for x in self.x]
        self.checks = self.points = 0

    def volts(self, x):
        a, b = self.traces
        return linear(*a, x)-linear(*b, x)

    def extrema(self, fit, bounds=None):
        error, intercept, slope = [Q(fit[k]) for k in ("minimum_V", "intercept_V", "slope_V_per_Ah")]
        if bounds is None:
            q0, q1, radius = self.q0, self.q1, self.radius
            vertices = ((q, y) for x, y in zip(self.x, self.y, strict=True)
                        for q in (max(q0, x-radius), min(q1, x+radius)))
            count = 2*len(self.x)
            valid = lambda q, x: q0 <= q <= q1 and abs(x-q) <= radius
        else:
            left, right = bounds
            i, j = bisect_right(self.x, left), bisect_left(self.x, right)
            ends = [(x, self.volts(x)) for x in (left, right)]
            vertices = iter(ends + list(zip(self.x[i:j], self.y[i:j], strict=True)))
            count = j-i+2
            valid = lambda q, x: q == x and left <= x <= right
        upper = max(abs(y-intercept-slope*q) for q, y in vertices)
        require(0 <= error == upper, "attained literal affine upper error")
        support = [tuple(map(Q, p)) for p in fit["support"]]
        require(all(valid(q, x) and y == self.volts(x) for q, y, x in support), "literal admissible contrast points")
        if len(support) == 2:
            (q, v, _), (r, w, _) = support
            require(q == r and abs(v-w)/2 == error, "same-charge two-point certificate")
        elif len(support) == 3:
            (a, v, _), (b, w, _), (c, y, _) = support
            require(a < b < c and abs(w-((c-b)*v+(b-a)*y)/(c-a))/2 == error, "signed chord certificate")
        else:
            require(not support and error == 0, "zero error certified by nonnegativity")
        self.checks += 1
        self.points += count
        return error


def dyadic(path, radius):
    require(all(p in "01" for p in path), "binary cover address")
    low = -radius + (int(path, 2) if path else 0)*2*radius/(1 << len(path))
    return low, low+2*radius/(1 << len(path))


def check_cell(plan, curve, record, q0, q1, r, threshold, archived):
    cover = record["cover"]
    paths = [leaf["path"] for leaf in cover]
    require(paths == sorted(set(paths)) and all(not b.startswith(a) for a, b in pairwise(paths))
            and sum(Q(1, 1 << len(p)) for p in paths) == 1, "disjoint complete dyadic cover")
    lows, highs = [], []
    for leaf in cover:
        a, b = dyadic(leaf["path"], r)
        require((a, b) == tuple(map(Q, leaf["shift_Ah"])), "same dyadic shift interval")
        lows.append(curve.extrema(leaf["intersection"], (q0+b, q1+a)))
        highs.append(curve.extrema(leaf["union"], (q0+a, q1+b)))

    def at(witness):
        s = Q(witness["shift_Ah"])
        require(-r <= s <= r, "admissible single-shift witness")
        return curve.extrema(witness, (q0+s, q1+s))

    best = [min(lows), at(record["best_witness"])]
    worst = [at(record["worst_witness"]), max(highs)]
    require(0 <= best[0] <= best[1] <= worst[0] <= worst[1]
            and list(map(Q, record["best_refitted_V"])) == best
            and list(map(Q, record["worst_refitted_V"])) == worst, "verified global extrema brackets")
    splits = len(cover)-1
    met = max(best[1]-best[0], worst[1]-worst[0]) <= Q(plan["extrema_width_V"])
    require(splits == record["additional_splits"] <= plan["maximum_shift_splits_per_cell"]
            and met == record["target_met"] and (met or splits == plan["maximum_shift_splits_per_cell"]),
            "registered numerical stop")
    require([Q(w["shift_Ah"]) for w in record["archived"]] == sorted(archived), "archived shift roster")
    for witness in record["archived"]:
        require(at(witness) == archived[Q(witness["shift_Ah"])], "archived exact refit parity")
    uniform = curve.extrema(record["fixed_absolute"], (q0-r, q1+r))
    nominal = curve.extrema(record["fixed_nominal"])
    require(worst[0] <= nominal and worst[1] <= uniform
            and record["all_refitted_at_threshold"] == (worst[1] <= threshold)
            and record["refitted_failure_witness"] == (worst[0] > threshold)
            and record["fixed_nominal_at_threshold"] == (nominal <= threshold), "verified threshold comparisons")
    return curve.checks, curve.points, len(cover)


def audit(plan, affine, context, refit, marker, path, read_settings):
    result = load(path)
    require(all(result[k] == v for k, v in marker.items())
            and set(result["cells"]) == set(map(str, affine["cells"])), "same frozen study and cell roster")
    traces = literal(context)
    fits = vertices = leaves = 0
    for cell in affine["cells"]:
        q0, q1, radius, threshold, archived = read_settings(affine, refit, cell)
        curve = LiteralContrast(traces[cell, 1], traces[cell, 2], q0, q1, radius)
        n_fits, n_vertices, n_leaves = check_cell(plan, curve, result["cells"][str(cell)], q0, q1, radius, threshold, archived)
        fits += n_fits
        vertices += n_vertices
        leaves += n_leaves
    return {"status": "PASS", "study_sha256": digest(path), "affine_certificates": fits,
            "literal_extremum_vertices": vertices, "shift_cover_leaves": leaves}
