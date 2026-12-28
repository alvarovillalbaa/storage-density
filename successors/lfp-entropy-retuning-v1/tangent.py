"""Bound the endpoint tangent remainder for all admissible quartic corrections."""

from fractions import Fraction as Q

from binodal import logarithm
from run_quartic_entropy import cells, composition_product, prior
from study import Interval as I, need


def point(value):
    return I(value)


def powers(value):
    square = value*value
    return square, square*value, square*square


def moments(a, b, x):
    d2, d3, d4 = powers(point(b-a))
    z = point(a)-x
    return d2/point(2), z*d2/point(2)+d3/point(3), z*z*d2/point(2)+point(2)*z*d3/point(3)+d4/point(4)


def jet(polys, where, k, z, floor):
    x = I(*where)
    p = composition_product(*where)
    dp = point(1)-point(2)*x
    n, dn, ddn = [prior.enclosure(poly, *where) for poly in polys]
    v = (point(k)*n-point(1))/p
    m = (point(k)*dn-v*dp)/p
    baseline = (point(k)*ddn+point(2)*v-point(2)*m*dp)/p
    w = point(z)-x
    c = (floor-v-m*w)/(w*w)
    return (v,m,c), (baseline-point(2)*c)/w


def fixed_terms(plan, ref, t0, fit):
    options = plan["figure6_holdout"]
    n = plan["contact_cells_per_axis"]
    (alo,ahi),(blo,bhi) = [tuple(map(Q,r)) for r in options["li_poor_contacts"]]
    need(0 < alo < ahi < blo < bhi < 1, "ordered contact bands")
    ln = logarithm(options["log_series_terms"], options["log_decimal_places"])
    dt = (Q(options["temperature_C"])-ref)/t0
    poly = [point(0),point(0),*(I(*span) for span in fit["coefficients"])]
    deriv = prior.derivative(poly)
    low, high = [], cells(blo,bhi,n)
    slope_at_b = prior.enclosure(deriv,blo,blo)+point(1+dt)*(ln(blo)-ln(1-blo))
    polynomial_at_b = prior.enclosure(poly,blo,blo)
    for a0,a1 in cells(alo,ahi,n):
        mid = (a0+a1)/2
        ideal = point(mid)*(ln(mid)-ln(blo))+point(1-mid)*(ln(1-mid)-ln(1-blo))
        base = point(1+dt)*ideal+prior.enclosure(poly,mid,mid)-polynomial_at_b+point(blo-mid)*prior.enclosure(deriv,blo,blo)
        entropy_slope = I(ln(a0).lo-ln(1-a0).hi,ln(a1).hi-ln(1-a1).lo)
        slope = point(1+dt)*entropy_slope+prior.enclosure(deriv,a0,a1)-slope_at_b
        low.append((I(a0,a1),mid,base,slope))
    return dt,blo,low,high


def necessary_floors(plan, ref, t0, excess, fit):
    w = Q(plan["test_warming_at_x"])
    y = Q(plan["test_li_rich_closure_at_x"])
    dr = Q(plan["source"]["apex_temperature_C"]["right"][1])-ref
    need(Q(plan["li_poor_partition_x"]) < w < fit["contacts"][2][1] < y < fit["contacts"][3][0]
         and dr > 0, "fixed witnesses in their registered domains")
    floor = (point(t0/dr)*prior.enclosure(excess,y,y)-point(1))/point(y*(1-y))
    return {"positive_warming": (w,point(-1/(w*(1-w)))), "li_rich_closed": (y,floor)}


def endpoint(polys, k, bounds, z, floor, terms, high_terms):
    x = I(*bounds)
    x_mid = sum(bounds)/2
    delta_x = x-point(x_mid)
    dt,b,lo_terms,_ = terms
    v_mid, m_mid, c_mid = jet(polys,(x_mid,x_mid),k,z,floor)[0]
    (v,m,c), factor = jet(polys,bounds,k,z,floor)
    margins = []
    for a,mid,base,slope in lo_terms:
        i,j,h = moments(mid,b,point(x_mid))
        at_mid = base+point(dt)*(v_mid*i+m_mid*j+c_mid*h)
        _,j,h = moments(mid,b,x)
        change_x = point(dt)*factor*((point(z)-x)*j-h)
        distance = point(b)-a
        s = a-x
        mean_h = v+m*(s+distance/point(2))+c*(s*s+s*distance+distance*distance/point(3))
        change_a = slope-point(dt)*distance*mean_h
        margins.append((at_mid+change_x*delta_x+change_a*(a-point(mid))).lo)
    curvature = []
    for b,N,p in high_terms:
        z_shift = b-x
        w = point(1)+p*(v+m*z_shift+c*z_shift*z_shift)
        curvature.append((point(dt)*w-N).lo)
    return min(margins),min(curvature)


def build_screen(plan,ref,t0,excess,fit):
    low_a,high_a = map(Q,plan["source"]["apex_composition"]["left"])
    split = Q(plan["li_poor_partition_x"])
    need(fit["contacts"][0][1] < low_a < split < high_a < fit["contacts"][1][0], "interior Li-poor closure band")
    deltas = [Q(t)-ref for t in plan["source"]["apex_temperature_C"]["left"]]
    need(0 < deltas[0] < deltas[1], "warm closure endpoints")
    terms = fixed_terms(plan,ref,t0,fit)
    high = [(I(*domain),prior.enclosure(excess,*domain),composition_product(*domain)) for domain in terms[3]]
    deriv = prior.derivative(excess)
    polys = (excess,deriv,prior.derivative(deriv))
    floors = necessary_floors(plan,ref,t0,excess,fit)
    d = plan["bound_rounding_denominator"]
    report = []
    for x in cells(low_a,split,plan["li_poor_apex_cells"]):
        outcomes = {key:[endpoint(polys,t0/dt,x,z,floor,terms,high) for dt in deltas] for key,(z,floor) in floors.items()}
        best = max(outcomes,key=lambda name:min(min(pair) for pair in outcomes[name]))
        lower = [[Q((component*d).__floor__(),d) for component in row] for row in outcomes[best]]
        report.append({"li_poor_cell":x,"coefficient_floor":best,"lower_endpoint_bounds":lower})
    minima = [min(bounds[i] for row in report for bounds in row["lower_endpoint_bounds"]) for i in range(2)]
    return {"status":"excluded" if min(minima)>0 else "unresolved","cells":report,
            "lower_tangent_remainder":minima[0],"lower_high_contact_curvature_numerator":minima[1]}
