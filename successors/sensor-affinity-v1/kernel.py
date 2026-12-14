"""Exact vertical minimax affine regression with finite primal/dual witnesses."""
from fractions import Fraction as Q


def hull(points):
    # Drop coordinate duplicates, retaining the earliest source row.
    unique = {}
    for x, y, row in points:
        unique.setdefault((x, y), row)
    ordered = [(x, y, unique[x, y]) for x, y in sorted(unique)]
    if len(ordered) < 2:
        return ordered
    def turn(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    lower, upper = [], []
    for target, sequence in [(lower, ordered), (upper, reversed(ordered))]:
        for point in sequence:
            while len(target) >= 2 and turn(target[-2], target[-1], point) <= 0:
                target.pop()
            target.append(point)
    return lower[:-1]+upper[:-1]


def fit(points, maximum_hull=2000):
    if not points:
        raise ValueError('empty sample')
    sx = max(x.denominator for x, _, _ in points)
    sy = max(y.denominator for _, y, _ in points)
    if any(sx % x.denominator or sy % y.denominator for x, y, _ in points):
        raise ValueError('dyadic common scales')
    integers = [(int(x*sx), int(y*sy), row) for x, y, row in points]
    boundary = hull(integers)
    if len(boundary) > maximum_hull:
        raise ValueError('registered hull resource cap')
    slopes = {Q(0)} if len({x for x, _, _ in boundary}) == 1 else set()
    for p, q in zip(boundary, boundary[1:]+boundary[:1]):
        if p[0] != q[0]:
            slopes.add(Q(q[1]-p[1], q[0]-p[0]))
    def width(a):
        values = [y*a.denominator-a.numerator*x for x, y, _ in boundary]
        return Q(max(values)-min(values), a.denominator)
    a = min(slopes, key=lambda value: (width(value), value))
    values = [(y*a.denominator-a.numerator*x, x, row) for x, y, row in integers]
    high = max(v[0] for v in values)
    low = min(v[0] for v in values)
    positive = [v for v in values if v[0] == high]
    negative = [v for v in values if v[0] == low]
    def ends(rows):
        return min(rows, key=lambda v: (v[1], v[2])), max(rows, key=lambda v: (v[1], -v[2]))
    pl, ph = ends(positive)
    ml, mh = ends(negative)
    target = max(pl[1], ml[1])
    if target > min(ph[1], mh[1]):
        raise ValueError('minimax active-x convex hulls do not meet')
    def mix(left, right):
        if left[1] == right[1]:
            return [(min(left[2], right[2]), Q(1))]
        span = right[1]-left[1]
        return [(left[2], Q(right[1]-target, span)), (right[2], Q(target-left[1], span))]
    weights = {}
    for sign, left, right in [(1, pl, ph), (-1, ml, mh)]:
        for row, weight in mix(left, right):
            weights[row] = weights.get(row, Q(0))+sign*weight/2
    by_row = {row: (x, y) for x, y, row in points}
    return {'slope_V_per_V': a*Q(sx, sy), 'offset_V': Q(high+low, 2*a.denominator*sy),
        'minimum_uniform_residual_V': Q(high-low, 2*a.denominator*sy),
        'positive_extreme_source_row': min(v[2] for v in positive),
        'negative_extreme_source_row': min(v[2] for v in negative),
        'dual': [{'source_row': row, 'weight': weight, 'sensor_top_V': by_row[row][0], 'sensor_bottom_V': by_row[row][1]}
                 for row, weight in sorted(weights.items()) if weight]}
