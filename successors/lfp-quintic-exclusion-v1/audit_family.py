"""Rebuild Hermite identities in power coordinates and repeat the coverage."""

from fractions import Fraction as Q
from itertools import product
from math import comb

from audit_quartic_entropy import decimal_log
from family import Family
from interval import Bound as B
from run_family import build, comparison_domain
from study import need


def polynomial(x, y, v, dv, w, dw):
    width = y - x
    c = (3 * (w - v) / width - 2 * dv - dw) / width
    d = (2 * (v - w) / width + dv + dw) / width**2
    local = v, dv, c, d
    return [sum(local[n] * comb(n, i) * (-x)**(n - i) for n in range(i, 4))
            for i in range(4)]


def value(poly, z, order=0):
    for _ in range(order):
        poly = [i * v for i, v in enumerate(poly) if i]
    return sum(v * z**i for i, v in enumerate(poly))


def reciprocal(x, order):
    return ((1 / x + 1 / (1 - x)), (-1 / x**2 + 1 / (1 - x)**2),
            (2 / x**3 + 2 / (1 - x)**3))[order]


def integral(poly, a, b, weight):
    def powers(p):
        return (b**(p + 1) - a**(p + 1)) / (p + 1)

    return sum(v * (powers(i + 1) - a * powers(i) if weight else powers(i))
               for i, v in enumerate(poly))


def midpoint_set(span):
    a, b = span
    return a, (a + b) / 2, b


def check_parts(fit, domain, contacts, delta):
    def bounded_log(z):
        return B(*decimal_log(z).bounds())

    family = Family(fit["coefficients"], delta, bounded_log)
    a, b = contacts[0][0], contacts[1][0]
    ideal = (B(a) * (bounded_log(a) - bounded_log(b))
             + B(1 - a) * (bounded_log(1 - a) - bounded_log(1 - b)))
    slope = bounded_log(a) - bounded_log(1 - a) - bounded_log(b) + bounded_log(1 - b)

    def contains(bound, target):
        point = target if isinstance(target, B) else B(target)
        need(bound.lo <= point.lo <= point.hi <= bound.hi, "rational reconstruction inside outward interval")

    count = 0
    for x, y, side in product(*map(midpoint_set, domain), (0, 1)):
        base = [i * (i - 1) * Q(span[side]) for i, span in enumerate(fit["coefficients"], 2)]

        def g(z, order=0):
            return reciprocal(z, order) + value(base, z, order)

        left = polynomial(x, y, g(x), g(x, 1), 0, 0)
        right = polynomial(x, y, 0, 0, g(y), g(y, 1))
        aux = polynomial(x, y, reciprocal(x, 0), reciprocal(x, 1), reciprocal(y, 0), reciprocal(y, 1))
        ideal_poly = [-(1 + delta) * c for c in aux]
        fields = (left, right, ideal_poly)
        local = family.on(B(x), B(y))

        for z in (a, (a + b) / 2, b):
            parts, gradients = local.curvature(B(z))
            for k, coefficients in enumerate(fields):
                whole = value(coefficients, z) + (1 + delta) * reciprocal(z, 0) * (k == 2)
                contains(parts[k], whole)
                for j, node in enumerate((x, y)):
                    at_node = ((g(node, 2) if k == j else 0)
                               - (1 + delta) * reciprocal(node, 2) * (k == 2))
                    correction = at_node - value(coefficients, node, 2)
                    slopes = (correction, 0) if j == 0 else (0, correction)
                    perturbation = polynomial(x, y, 0, slopes[0], 0, slopes[1])
                    contains(gradients[j][k], value(perturbation, z))
                count += 3

        tangent = local.tangent(a, b)
        change = local.tangent_gradients((a, a), b)
        for k, coefficients in enumerate(fields):
            target = B(integral(coefficients, a, b, True))
            if k == 2:
                target = target + B(1 + delta) * ideal
            # The two log formulas enclose the same value independently.
            tangent[k].intersect(target)
            for j, node in enumerate((x, y)):
                at_node = ((g(node, 2) if k == j else 0)
                           - (1 + delta) * reciprocal(node, 2) * (k == 2))
                correction = at_node - value(coefficients, node, 2)
                slopes = (correction, 0) if j == 0 else (0, correction)
                perturbation = polynomial(x, y, 0, slopes[0], 0, slopes[1])
                contains(change[j][k], integral(perturbation, a, b, True))
            target = B(-integral(coefficients, a, b, False))
            if k == 2:
                target = target + B(1 + delta) * slope
            change[2][k].intersect(target)
            count += 4
    return count


def audit(plan, t0, fits, witnesses, saved, marker):
    need(all(saved[k] == v for k, v in marker.items())
         and saved["cases"].keys() == plan["cases"].keys(), "same frozen family comparison")
    for row in saved["cases"].values():
        case = row["certificate"]
        if case["status"] == "excluded":
            need(not case["unresolved"] and Q(case["excluded_fraction_of_apex_rectangle"]) == 1,
                 "an exclusion requires the entire apex rectangle")
    delta = (Q(plan["figure6_holdout"]["temperature_C"]) - Q(plan["reference_temperature_C"])) / t0
    fresh = build(plan, t0, fits, witnesses, marker, independent_log=decimal_log, reversed_probes=True)
    need(fresh["accepted_quintic_reference_witness"] == saved["accepted_quintic_reference_witness"],
         "same retained feasible witness")
    checks = {}
    for name, old in saved["cases"].items():
        record = fresh["cases"][name]
        domain, settings = comparison_domain(plan, name)
        contacts = [tuple(map(Q, span)) for span in settings["figure6_holdout"]["li_poor_contacts"]]
        count = check_parts(fits[record["reference"]], domain, contacts, delta)
        origin, verify = old["certificate"], record["certificate"]
        need(record["reference"] == old["reference"] and record["contact_bands"] == old["contact_bands"]
             and origin["status"] == verify["status"] and
             Q(origin["excluded_fraction_of_apex_rectangle"]) == verify["excluded_fraction_of_apex_rectangle"],
             "same exclusion scope and verified coverage")
        for field in ("minimum_tangent_remainder", "minimum_upper_band_curvature"):
            need(origin[field] is None and verify[field] is None or
                 0 < Q(origin[field]) <= verify[field], "same conservative positive lower bound")
        if origin["status"] == "excluded":
            need(not origin["unresolved"] and not verify["unresolved"]
                 and verify["excluded_fraction_of_apex_rectangle"] == 1, "full closed rectangular cover")
        checks[name] = {"coverage": verify, "power_basis_checks": count}
    return {"status": "PASS", "cases": checks}
