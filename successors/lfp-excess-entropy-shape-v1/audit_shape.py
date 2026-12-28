"""Rebuild the shape exclusion after clearing the curvature denominators."""

from fractions import Fraction as Q

from audit_temperature import coefficients, range_from_products
from study import Interval as I, need


def audit(plan, source, ref, t0, fits, baseline, result, marker):
    need(all(result[k] == v for k, v in marker.items()) and set(result["fits"]) == set(fits), "frozen shape study identity")
    checks = {}
    xlo, xhi = map(Q, source["apex_composition"]["left"])
    tlo, thi = map(Q, source["apex_temperature_C"]["left"])
    rich_delta = I(Q(source["apex_temperature_C"]["right"][1])-ref)
    cells = plan["li_poor_apex_cells"]
    need(ref < tlo < thi and rich_delta.lo > 0 and 0 < xlo < xhi < 1, "positive temperatures and denominator")
    for model, fit in fits.items():
        item = result["fits"][model]
        y = sum(map(Q, baseline["fits"][model]["gaps"]["right"]["maximum_x"]))/2
        c, d = fit["contacts"][2:]
        need(c[1] < y < d[0] and Q(item["li_rich_witness_x"]) == y, "inherited interior witness")
        polynomial = coefficients(fit)
        polynomial[0] -= I(1)
        derivative = [I(i)*value for i, value in enumerate(polynomial) if i]
        rich = rich_delta-I(t0)*range_from_products(polynomial, (y, y))
        need(len(item["cells"]) == cells, "complete composition partition")
        scaled_uppers, reported = [], []
        for i, row in enumerate(item["cells"]):
            a,b = (xlo+(xhi-xlo)*Q(k, cells) for k in (i, i+1))
            need(tuple(map(Q, row["x"])) == (a,b), "exact partition endpoints")
            point = I(a,b)
            p = range_from_products([I(0), I(1), I(-1)], (a,b))
            p_derivative = I(1)-I(2)*point
            n = I(t0)*range_from_products(polynomial, (a,b))
            n_dot = I(t0)*range_from_products(derivative, (a,b))
            for temperature, saved in zip((tlo, thi), row["margins_K"], strict=True):
                delta = I(temperature-ref)
                distance = I(y)-point
                volume = (n-delta)*(p-distance*p_derivative)+distance*n_dot*p
                denominator = delta*p*p
                need(denominator.lo > 0, "strictly positive cleared factor")
                margin = denominator*rich+rich_delta*I(y*(1-y))*volume
                scaled_uppers.append(margin.hi)
                lower, upper = map(Q, saved)
                need(lower <= upper, "ordered reported interval")
                reported.append(upper)
        need(max(reported) == Q(item["maximum_upper_margin_K"]), "same maximum reported bound")
        excluded = max(reported) < 0
        if excluded:
            need(max(scaled_uppers) < 0, "independent exclusion over all endpoints and cells")
        need(item["status"] == ("family_excluded" if excluded else "unresolved"), "preserved shape result")
        checks[model] = {"status": item["status"], "endpoint_cell_checks": len(scaled_uppers),
                         "maximum_scaled_upper_bound_K2": max(scaled_uppers)}
    return {"status": "PASS", "fits": checks}
