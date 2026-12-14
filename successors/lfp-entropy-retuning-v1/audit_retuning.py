"""Audit the full composition cover using the free-energy polynomial."""

from fractions import Fraction as Q
from functools import lru_cache

from audit_quartic_entropy import audit_exclusion, decimal_log, spans
from audit_temperature import coefficients, range_from_products
from study import Interval as I, need


def derive(poly):
    return [I(i)*c for i,c in enumerate(poly) if i]


def correction(poly,location,k,z,level):
    x = I(*location)
    p = range_from_products([I(0),I(1),I(-1)],location)
    p_prime = I(1)-I(2)*x
    F = I(k)*range_from_products(poly,location)-I(1)
    F1 = I(k)*range_from_products(derive(poly),location)
    F2 = I(k)*range_from_products(derive(derive(poly)),location)
    v = F/p
    m = (F1*p-F*p_prime)/(p*p)
    m_prime = (F2+I(2)*v-I(2)*m*p_prime)/p
    d = I(z)-x
    c = (level-v-m*d)/(d*d)
    c_prime = (I(2)*c-m_prime)/d
    a = v-m*x+c*x*x
    b = m-I(2)*c*x
    a_prime = (I(2)*c-m_prime)*x+c_prime*x*x
    b_prime = m_prime-I(2)*c-I(2)*c_prime*x
    return (a,b,c),(a_prime,b_prime,c_prime)


def total_polynomial(P,delta,abc):
    output = list(P)
    for k,c in enumerate(abc,2):
        output[k] += I(delta/Q((k-1)*k))*c
    return output


def audit_tangents(plan,ref,t0,fit,excess,screen):
    P = [I(0),I(0),*(I(*span) for span in fit["coefficients"])]
    xlo,xhi = Q(plan["source"]["apex_composition"]["left"][0]),Q(plan["li_poor_partition_x"])
    needed = plan["figure6_holdout"]
    d = (Q(needed["temperature_C"])-ref)/t0
    (alo,ahi),(b,bmax) = [tuple(map(Q,c)) for c in needed["li_poor_contacts"]]
    want = [Q(t)-ref for t in plan["source"]["apex_temperature_C"]["left"]]
    y = Q(plan["test_li_rich_closure_at_x"])
    w = Q(plan["test_warming_at_x"])
    last_rich = Q(plan["source"]["apex_temperature_C"]["right"][1])-ref
    need(fit["contacts"][0][1] < xlo < xhi < fit["contacts"][1][0]
         and fit["contacts"][2][1] < y < fit["contacts"][3][0]
         and xhi < w < y and 0 < d and 0 < want[0] < want[1] and last_rich > 0,"same physical branch constraints")
    levels = {"positive_warming":(w,I(-1/(w*(1-w)))),
              "li_rich_closed":(y,(I(t0/last_rich)*range_from_products(excess,(y,y))-I(1))/I(y*(1-y)))}

    @lru_cache(maxsize=256)
    def log(x):
        return decimal_log(x)

    def ideal(x):
        return I(x)*log(x)+I(1-x)*log(1-x)

    def ideal_slope(a,b):
        return I(log(a).lo-log(1-a).hi,log(b).hi-log(1-b).lo)

    lower_at_b = ideal(b)
    log_slope_b = ideal_slope(b,b)
    n = plan["contact_cells_per_axis"]
    lows = []
    for u,v in spans(alo,ahi,2*n):
        a = (u+v)/2
        def weighted(k):
            return (b**(k+2)-a**(k+2))/Q(k+2)-a*(b**(k+1)-a**(k+1))/Q(k+1)
        s = ideal(a)-lower_at_b+I(b-a)*log_slope_b
        lows.append((u,v,a,[I(weighted(k)) for k in range(3)],I(1+d)*s,I(1+d)*(ideal_slope(u,v)-log_slope_b)))
    highs = list(spans(b,bmax,n))
    m = plan["li_poor_apex_cells"]
    tangent_checks = curvature_checks = 0
    reported = [[],[]]
    for domain,row in zip(spans(xlo,xhi,m),screen["cells"],strict=True):
        need(tuple(map(Q,row["li_poor_cell"])) == domain,"contiguous audited apex intervals")
        z,level = levels[row["coefficient_floor"]]
        for pair in row["lower_endpoint_bounds"]:
            a,c = map(Q,pair)
            reported[0].append(a)
            reported[1].append(c)
        need(len(row["lower_endpoint_bounds"]) == len(want),"both closure temperature endpoints")
        for branch in spans(*domain,plan["audit_subdivisions_per_apex_cell"]):
            x = sum(branch)/2
            shifts = I(branch[0]-x,branch[1]-x)
            for dt in want:
                cc,dc = correction(excess,branch,t0/dt,z,level)
                fixed = correction(excess,(x,x),t0/dt,z,level)[0]
                p0 = total_polynomial(P,d,fixed)
                db0 = range_from_products(derive(p0),(b,b))
                v_b0 = range_from_products(p0,(b,b))
                slope_interval = derive(total_polynomial(P,d,cc))
                db = range_from_products(slope_interval,(b,b))
                for u,v,a,weight,ideal_tangent,ideal_slope_difference in lows:
                    mid = ideal_tangent+range_from_products(p0,(a,a))-v_b0+I(b-a)*db0
                    dx = I(d)*sum((weight[i]*dc[i] for i in range(3)),I(0))
                    da = ideal_slope_difference+range_from_products(slope_interval,(u,v))-db
                    bound = mid+dx*shifts+da*I(u-a,v-a)
                    tangent_checks += bound.lo > 0
                second = derive(slope_interval)
                for u,v in highs:
                    p = range_from_products([I(0),I(1),I(-1)],(u,v))
                    bound = I(1+d)+p*range_from_products(second,(u,v))
                    curvature_checks += bound.lo > 0
    scale = plan["audit_subdivisions_per_apex_cell"]*m*len(want)*n
    lo_tangent,lo_curvature = map(min,reported)
    need(lo_tangent == Q(screen["lower_tangent_remainder"]) and lo_curvature == Q(screen["lower_high_contact_curvature_numerator"]),
         "same stored lower endpoints")
    if screen["status"] == "excluded":
        need(min(lo_tangent,lo_curvature)>0 and tangent_checks==2*scale and curvature_checks==scale,
             f"independent tangent and curvature signs ({tangent_checks}/{2*scale}, {curvature_checks}/{scale})")
    else:
        need(screen["status"] == "unresolved" and min(lo_tangent,lo_curvature)<=0,"preserved unresolved family result")
    return {"status":screen["status"],"positive_tangent_checks":tangent_checks,"required_tangent_checks":2*scale,
            "positive_curvature_checks":curvature_checks,"required_curvature_checks":scale}


def audit(plan,ref,t0,fit,bridge,result,marker):
    need(all(result[k] == v for k,v in marker.items()),"same frozen study identity")
    excess = coefficients(fit)
    excess[0] -= I(1)
    upper = audit_exclusion(bridge,ref,t0,"quintic",fit,excess,result["upper_apex_bridge"])
    lower = audit_tangents(plan,ref,t0,fit,excess,result["tangent_screen"])
    full = upper["status"] == lower["status"] == "excluded"
    need(result["status"] == ("family_excluded" if full else "unresolved"),"same complete scientific result")
    return {"status":"PASS","family_result":result["status"],"upper_apex_bridge":upper,"tangent_screen":lower}
