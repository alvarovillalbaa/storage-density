"""Screen low-order excess free energies against two coexistence pairs."""

import argparse
from collections import deque
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, default=str) + "\n").encode()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def claim(path, value):
    with path.open("xb") as stream:
        stream.write(encode(value))


class Interval:
    def __init__(self, lo, hi=None):
        self.lo, self.hi = Q(lo), Q(lo if hi is None else hi)

    def __add__(self, other):
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + -other

    def __mul__(self, other):
        products = [a*b for a in self.bounds() for b in other.bounds()]
        return Interval(min(products), max(products))

    def __truediv__(self, other):
        need(other.lo > 0 or other.hi < 0, "denominator excludes zero")
        return self * Interval(1/other.hi, 1/other.lo)

    def bounds(self):
        return self.lo, self.hi


def entropy_differences(plan):
    n = plan["log_terms"]
    denominator = 10**plan["log_decimal_places"]

    @lru_cache(maxsize=8192)
    def logarithm(x):
        z = (x-1)/(x+1)
        power = z
        square = z*z
        partial = Q(0)
        for k in range(n):
            partial += 2*power/(2*k+1)
            power *= square
        error = 2*abs(power)/((2*n+1)*(1-square))
        return Interval(Q(((partial-error)*denominator).__floor__(), denominator),
                        Q(((partial+error)*denominator).__ceil__(), denominator))

    def second(a, b, reflected):
        if reflected:
            f = lambda x: Interval(1-x)*logarithm(1-x)
            derivative = -logarithm(1-a)-Interval(1)
        else:
            f = lambda x: Interval(x)*logarithm(x)
            derivative = logarithm(a)+Interval(1)
        delta = Interval(b-a)
        return (f(b)-f(a)-derivative*delta)/(delta*delta)

    @lru_cache(maxsize=32768)
    def third(a, b):
        return (second(1-b, 1-a, True)+second(1-b, 1-a, False)
                -second(a, b, True)-second(a, b, False))/Interval(b-a)

    def bound(a, b):
        left, right = tuple(Interval(x, y) for x, y in (a, b))
        lo = second(left.hi, right.hi, False).lo + second(left.lo, right.lo, True).lo
        hi = second(left.lo, right.lo, False).hi + second(left.hi, right.hi, True).hi
        return Interval(lo, hi), Interval(third(left.lo, right.lo).lo, third(left.hi, right.hi).hi)

    return bound


def residual(cell, bound):
    a, b, c, d = [Interval(*r) for r in cell]
    left2, left3 = bound(cell[0], cell[1])
    right2, right3 = bound(cell[2], cell[3])
    quartic = (left3-right3)/(Interval(2)*(c+d-a-b))
    cubic = -left3-Interval(2)*(a+b)*quartic
    linear_feature = Interval(2)*(c-a)+d-b
    quadratic_feature = Interval(3)*(c*c-a*a)+Interval(2)*(c*d-a*b)+d*d-b*b
    return left2-right2-cubic*linear_feature-quartic*quadratic_feature


def screen(plan, nominal, tolerance, bound):
    outer = tuple((x-tolerance, x+tolerance) for x in nominal)
    queue = deque([("", outer)])
    leaves = {}
    visited = 0
    while queue and visited < plan["maximum_boxes_per_tolerance"]:
        node, cell = queue.popleft()
        visited += 1
        band = residual(cell, bound)
        if band.lo > 0 or band.hi < 0 or len(node) == plan["maximum_box_depth"]:
            leaves[node] = band.bounds()
            continue
        axis = max(range(4), key=lambda k: cell[k][1]-cell[k][0])
        a, b = cell[axis]
        m = (a+b)/2
        queue.extend((node + bit, cell[:axis] + (interval,) + cell[axis+1:])
                     for bit, interval in (("0", (a, m)), ("1", (m, b))))
    pending = [node for node, _ in queue]
    unresolved = sum(lo <= 0 <= hi for lo, hi in leaves.values()) + len(pending)
    return {"visited": visited, "leaves": leaves, "pending": pending, "unresolved": unresolved,
            "status": "excluded" if not unresolved else "unresolved"}


def fit(nominal, bound):
    def features(a, b):
        return [
            [Q(1), 2*a+b, 3*a*a+2*a*b+b*b, 4*a**3+3*a*a*b+2*a*b*b+b**3],
            [Q(0), Q(1), 2*(a+b), 3*a*a+4*a*b+3*b*b],
        ]

    a, b, c, d = nominal
    matrix = features(a, b) + features(c, d)
    rhs = [-u for l, r in ((a, b), (c, d)) for u in bound((l, l), (r, r))]
    # Exact rational elimination of the feature matrix preserves the interval right side.
    for i in range(4):
        pivot = next(k for k in range(i, 4) if matrix[k][i])
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        rhs[i], rhs[pivot] = rhs[pivot], rhs[i]
        scale = matrix[i][i]
        matrix[i] = [v/scale for v in matrix[i]]
        rhs[i] = rhs[i]/Interval(scale)
        for row in (k for k in range(4) if k != i):
            factor = matrix[row][i]
            matrix[row] = [v-factor*u for v, u in zip(matrix[row], matrix[i], strict=True)]
            rhs[row] = rhs[row]-Interval(factor)*rhs[i]
    positions = [a, (a+b)/2, b, c, (c+d)/2, d]
    slopes = []
    for x in positions:
        curvature = Interval(1/(x*(1-x)))
        for power, coeff in enumerate(rhs, start=2):
            curvature += Interval(power*(power-1)*x**(power-2))*coeff
        slopes.append(curvature.bounds())
    supported = all(hi < 0 if i in (1, 4) else lo > 0 for i, (lo, hi) in enumerate(slopes))
    return {"coefficients_p2_through_p5": [value.bounds() for value in rhs],
            "curvature_points": positions, "curvature_intervals": slopes,
            "global_two_gap_envelope": supported}


def build(plan, marker):
    points = tuple(map(Q, plan["nominal_x"]))
    bound = entropy_differences(plan)
    return marker | {
        "cubic_class_two_gap_impossible": True,
        "quartic_nominal_residual": residual(tuple((x, x) for x in points), bound).bounds(),
        "quartic_screens": {t: screen(plan, points, Q(t), bound) for t in plan["composition_tolerances"]},
        "quintic_nominal": fit(points, bound),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan = read(HERE / "protocol.json")
    names = ("README.md", "protocol.json", "study.py", "audit.py")
    freeze = {"study": plan["study"], "files_sha256": {name: digest(HERE/name) for name in names}}
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh LiFePO4 study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    need(freeze == read(FREEZE) and digest(FREEZE) == args.freeze_sha256, "pinned LiFePO4 freeze")
    marker = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first, marker)
        claim(RESULT, build(plan, marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned LiFePO4 result")
    if args.action == "replay":
        need(encode(build(plan, marker)) == RESULT.read_bytes(), "byte-identical LiFePO4 replay")
        print(args.study_sha256)
    else:
        from audit import audit
        print(encode(audit(plan, read(RESULT)) | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
