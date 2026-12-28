"""Choose tilted potential parameters, then certify them with directed integers."""

from fractions import Fraction as Q
from itertools import pairwise
from math import ceil, fsum, lcm, log, sqrt

from run_offset import cuts, divide, integral_ticks, restrict, trial_offset
from run_path import cell_edges
from run_peak import entropy_support


def mesh(plan, old, coarse):
    base = coarse["composition_denominator"]
    n = plan["certificate_mesh_denominator"]
    unit = lcm(base,n)*2**plan["maximum_rectangle_splits_per_path"]
    factor = unit//base
    minima = [t*factor for t in coarse["minimum_ticks"]]
    peaks = [t*factor for t in coarse["peak_ticks"]]
    # Keep every predecessor knot as well as the new uniform partition.
    tail = [unit//2**k for k in range(1,old["dyadic_endpoint_refinement"]+1)]
    points = sorted({*(t*(unit//n) for t in range(n+1)),*minima,*peaks,*tail,*(unit-t for t in tail)})
    return unit,points,minima,peaks


def spectral(m,w,b,q,units):
    lo,hi = entropy_support(m,min(q,1-m),units)
    deficit = max(0,2*w-b-lo)
    a = 1/(m*(1-m))-hi-2*deficit
    c = 3*(b-deficit)
    return a>0 and c>0 and a*c>4*deficit**2


def bulk(w,x):
    return w*x*(1-x) + (x*log(x) if x else 0) + ((1-x)*log(1-x) if x<1 else 0)


def surrogate(plan,w,m,b,box):
    a,d,p,q = box
    n = plan["surrogate_cells_per_interval"]
    w,m,b,a,d,p,q = map(float,(w,m,b,a,d,p,q))
    center = bulk(w,m)
    K = sqrt(2*b)/3.141592653589793
    width = (p-d)/n
    domain = [(x-m,bulk(w,x)-center) for x in (a+(q-a)*i/n for i in range(n+1))]
    path = [(x-m,bulk(w,x)-center) for x in (d+(p-d)*i/n for i in range(n+1))]

    def at(t):
        floor = max(0,max(s*t-f for s,f in domain))
        values = [f-t*s for s,f in path]
        floor = max(floor,-min(values))

        def roots(A):
            return (sqrt(max(0,v+A)) for v in values)

        low,high = floor,floor+b
        for _ in range(plan["offset_search_steps"]):
            mid = (low+high)/2
            derivative = fsum(1/(u+v) if u+v else float("inf") for u,v in pairwise(roots(mid)))
            if K*width*derivative > 1:
                low = mid
            else:
                high = mid
        area = width*fsum(2*(u*u+u*v+v*v)/(3*(u+v)) if u+v else 0 for u,v in pairwise(roots(high)))
        return K*area-high,high

    lo,hi = -2*abs(w),2*abs(w)
    golden = 0.6180339887498949
    left,right = hi-golden*(hi-lo),lo+golden*(hi-lo)
    first,second = at(left),at(right)
    for _ in range(plan["golden_section_steps"]):
        if first[0] < second[0]:
            lo,left,first = left,right,second
            right = lo+golden*(hi-lo)
            second = at(right)
        else:
            hi,right,second = right,left,first
            left = hi-golden*(hi-lo)
            first = at(left)
    return (left,first[1]) if first[0] >= second[0] else (right,second[1])


def search(plan,w,m,b,mesh_data,roots,scale,pi):
    den,points,minima,peaks = mesh_data
    mean = m*den
    endpoints = cell_edges(points,den,m,w,scale)
    slope_units = plan["slope_units"]
    tilt_den = int(den*slope_units)
    shifts = [int(x-mean)*scale for x in points]

    def lower_panels(parts,t):
        panels = []
        for i,left,right in parts:
            a0,b0 = endpoints[i]
            a = a0+(-t*shifts[i])//tilt_den
            c = b0+(-t*shifts[i+1])//tilt_den
            start,end = points[i:i+2]
            panels.extend(restrict([(a,c)],(start,end),[(0,left,right)]))
        return panels

    def transition(box,hint):
        a,d,p,q = box
        if p <= d:
            return None
        domain, path = cuts(points,a,q),cuts(points,d,p)

        def attempt(t,proposed):
            least = max(0,-min(min(u,v) for _,u,v in lower_panels(domain,t)))
            panels = lower_panels(path,t)
            A = max(least,proposed)
            area = integral_ticks(panels,A,scale)
            if 2*b*area**2 > (pi*A*den)**2:
                return {"kind":"transition","slope_ticks":t,"offset_ticks":A}
            A = trial_offset(panels,least,scale,den,b,pi,plan["offset_search_steps"])
            if 2*b*integral_ticks(panels,A,scale)**2 > (pi*A*den)**2:
                return {"kind":"transition","slope_ticks":t,"offset_ticks":A}
            return None

        if hint is not None:
            saved = attempt(hint,0)
            if saved is not None:
                return saved
        approx,offset = surrogate(plan,w,m,b,tuple(Q(x,den) for x in box))
        return attempt(round(approx*slope_units),ceil(offset*scale))

    def cover(box,hint,remaining):
        a,d,p,q = box
        if spectral(m,w,b,Q(q,den),scale):
            return {"kind":"spectral"}
        certificate = transition(box,hint)
        if certificate is not None:
            return certificate
        if remaining == 0:
            return {"kind":"open"}
        children = []
        for child in divide(box):
            proof = cover(child,hint,remaining-1)
            children.append(proof)
            if not complete(proof):
                break
        return {"kind":"split","children":children}

    attempted = []
    for i,j,hint in roots:
        box = (minima[i],minima[i+1],peaks[j],peaks[j+1])
        proof = cover(box,hint,plan["maximum_rectangle_splits_per_path"])
        attempted.append({"root_indices":[i,j],"tree":proof})
        if not complete(proof):
            break
    return attempted


def complete(proof):
    if proof["kind"] == "split":
        children = proof["children"]
        return len(children)==2 and all(map(complete,children))
    return proof["kind"] != "open"
