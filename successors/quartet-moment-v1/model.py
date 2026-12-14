"""Exact local positive-spectrum closure gate; no finite-tau realization claim."""
from fractions import Fraction as F


def moments(z):
    return tuple(a - b for a, b in zip(z, z[1:]))


def cone(z):
    a, b, c = moments(z)
    return a >= 0 and b >= c >= 0 and a * c >= b * b


def quick_refutation(y, e):
    """Strict separating inequalities, with the full voltage-box L1 penalty."""
    for w in [(1, -1, 0, 0), (0, 1, -1, 0), (0, 0, 1, -1), (1, -2, 1, 0), (0, 1, -2, 1)]:
        if sum(a * b for a, b in zip(w, y)) + e * sum(map(abs, w)) < 0:
            return True
    a, b, c = moments(y)
    roots = [(0, 1), (1, 1)]
    n, d = b + c, a + b
    if d < 0:
        n, d = -n, -d
    if d and 0 <= n <= d:
        roots.append((n, d))
    return any(a * n * n - 2 * b * n * d + c * d * d + 2 * e * (n + d) ** 2 < 0 for n, d in roots)


def clip(poly, a, b, c):
    if not poly:
        return []
    result = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            result.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = F(-fp, fq - fp)
            result.append(tuple(x + t * (z - x) for x, z in zip(p, q)))
    return list(dict.fromkeys(result))


def polygon(y, e, branch):
    A, D, E = y[0] + e, y[3] - e, y[3] + e
    lo, hi = y[1] - e, y[1] + e
    bottom, top = y[2] - e, y[2] + e
    poly = list(dict.fromkeys([(lo, bottom), (hi, bottom), (hi, top), (lo, top)]))
    inequalities = [(1, 0, A), (-1, 1, 0)]
    if branch == 1:
        inequalities += [(0, -1, -D), (-1, 2, D)]
    else:
        inequalities += [(1, -2, -D), (-1, 2, E), (2, -1, A)]
    for a, b, c in inequalities:
        poly = clip(poly, a, b, c)
    return poly


def quadratic(u, v, A, D):
    return (A - u) * (v - D) - (u - v) ** 2


def maximum(poly, A, D):
    if not poly:
        return None
    candidates = list(poly)
    # A strictly concave quadratic attains its maximum at an interior stationary
    # point, an edge stationary point, or a vertex, including degenerate polygons.
    stationary = (F(A + 2 * D, 3), F(2 * A + D, 3))
    for p, q in zip(poly, poly[1:] + poly[:1]):
        du, dv = q[0] - p[0], q[1] - p[1]
        curvature = du * du - du * dv + dv * dv
        if curvature:
            slope = (-2 * p[0] + p[1] + D) * du + (p[0] - 2 * p[1] + A) * dv
            t = F(slope, 2 * curvature)
            if 0 <= t <= 1:
                candidates.append((p[0] + t * du, p[1] + t * dv))
    # Containment via the polygon's defining inequalities is checked by caller.
    candidates.append(stationary)
    return candidates


def inside(u, v, y, e, branch):
    A, D, E = y[0] + e, y[3] - e, y[3] + e
    common = y[1] - e <= u <= y[1] + e and y[2] - e <= v <= y[2] + e and v <= u <= A
    return common and (v >= D and 2 * v - u <= D if branch == 1 else D <= 2 * v - u <= E and 2 * u - v <= A)


def witness(y, e, u, v):
    z = (y[0] + e, u, v, max(y[3] - e, 2 * v - u))
    if all(abs(x - t) <= e for x, t in zip(z, y)) and cone(z):
        return z
    return None


def feasible(y, e):
    if len(y) != 4 or e < 0:
        raise ValueError('four voltages and nonnegative uniform allowance required')
    if cone(y):
        return True
    if e == 0 or quick_refutation(y, e):
        return False
    if max(y) - min(y) <= 2 * e:
        return True
    for u in [y[1], y[1] - e, y[1] + e]:
        for v in [y[2], y[2] - e, y[2] + e]:
            if witness(y, e, u, v) is not None:
                return True
    second = polygon(y, e, 2)
    if second:
        assert witness(y, e, *second[0]) is not None
        return True
    first = polygon(y, e, 1)
    A, D = y[0] + e, y[3] - e
    candidates = maximum(first, A, D)
    if candidates is None:
        return False
    for u, v in candidates:
        if inside(u, v, y, e, 1) and quadratic(u, v, A, D) >= 0:
            assert witness(y, e, u, v) is not None
            return True
    return False
