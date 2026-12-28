"""Reconstruct the spectral and transition inequalities on the full cover."""

from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import floor, isqrt, lcm

from audit_path import brackets, bulk, ln, pi_limit
from run_dual import LOWER, OPEN, UNIFORM, need


def mean_root(a,b):
    if a==b:
        return a
    return 2*(b**3-a**3)//(3*(b**2-a**2))


def check_cover(plan,old,coarse,previous,w,m,base,b,attempt):
    base_den = coarse["composition_denominator"]
    n = plan["certificate_mesh_denominator"]
    D = lcm(base_den,n)*2**plan["maximum_rectangle_splits_per_path"]
    minima = [Q(t,base_den) for t in coarse["minimum_ticks"]]
    peaks = [Q(t,base_den) for t in coarse["peak_ticks"]]
    tail = [Q(1,2**k) for k in range(1,old["dyadic_endpoint_refinement"]+1)]
    mesh = sorted({*(Q(t,n) for t in range(n+1)),*minima,*peaks,*tail,*(1-t for t in tail)})
    need(all((x*D).denominator == 1 for x in mesh),"registered composition denominator")
    points = [int(x*D) for x in mesh]
    scale,resolution = old["lower_potential_units"],old["stiffness_units"]
    top = bulk(m,w)[1]
    base_edges = [brackets(a,c,w,top,scale*scale) for a,c in pairwise(mesh)]
    pi = Q(old["pi_upper"])
    T = plan["slope_units"]
    counts = Counter()

    @lru_cache(maxsize=None)
    def relative_entropy_coeff(q):
        x = min(q,1-m)
        first,second = ln(x/m),ln((1-x)/(1-m))
        return tuple(2*(x*u+(1-x)*v)/(x-m)**2 for u,v in zip(first,second,strict=True))

    def panels(lo,hi,t):
        for i in range(bisect_right(points,lo)-1,bisect_left(points,hi)):
            u,v = points[i:i+2]
            start,end = max(lo,u),min(hi,v)
            a,c = base_edges[i]

            def at(x):
                return floor(scale*((a*(v-x)+c*(x-u))/(v-u)-Q(t,T)*(Q(x,D)-m)))

            yield end-start,at(start),at(end)

    def verify_node(box,proof,depth):
        a,d,p,q = box
        kind = proof["kind"]
        counts[kind] += 1
        if kind == "open":
            need(depth == 0,"open leaf reaches registered depth")
            return False
        if kind == "spectral":
            lo,hi = relative_entropy_coeff(Q(q,D))
            s = max(Q(0),2*w-b-lo)
            left = 1/(m*(1-m))-hi-2*s
            right = 3*b-3*s
            need(left>0 and right-4*s*s/left>0,"positive spectral form at maximum composition")
            return True
        if kind == "transition":
            t,A = proof["slope_ticks"],proof["offset_ticks"]
            need(abs(t)<=2*w*T and A>=0 and d<p,"registered tilt and nonempty crossed span")
            need(all(min(u,v)+A>=0 for _,u,v in panels(a,q,t)),"nonnegative shifted potential")
            integral = sum(length*mean_root(isqrt(scale*(u+A)),isqrt(scale*(v+A)))
                           for length,u,v in panels(d,p,t))
            need(2*b*integral**2 > (pi*A*D)**2,"strict transition energy above the homogeneous field")
            return True
        need(kind=="split" and depth>0,"only registered bisecting nodes")
        if d-a >= q-p:
            middle = (a+d)//2
            parts = (a,middle,p,q),(middle,d,p,q)
        else:
            middle = (p+q)//2
            parts = (a,d,p,middle),(a,d,middle,q)
        children = proof["children"]
        need(len(children) in (1,2),"one failed child or two evaluated children")
        done = [verify_node(box,card,depth-1) for box,card in zip(parts,children)]
        need((len(done)==1 and not done[0]) or (len(done)==2 and done[0]),"complete cover or first unresolved child")
        return len(done)==2 and all(done)

    earlier = {tuple(c["root_indices"]) for c in previous["attempted_boxes"] if c["proof"]["status"]=="certified"}
    required = {}
    for i,strip in enumerate(coarse["split_bins"]):
        for j,c in enumerate(strip):
            tick = min(c[0],coarse["one_sided_bins"][j][0])
            if not (b>=base and (i,j) in earlier) and Q(tick,resolution)>b:
                required[i,j] = tick
    order = sorted(required,key=lambda ij:(-required[ij],*ij))
    boxes = attempt["attempted_boxes"]
    need(attempt["required_roots"]==len(order) and len(boxes)<=len(order),"whole minimum and maximum cover accounted for")
    statuses = []
    for (i,j),card in zip(order,boxes):
        need(card["root_indices"]==[i,j],"literal uncovered root order")
        bounds = tuple(int(D*v) for v in (minima[i],minima[i+1],peaks[j],peaks[j+1]))
        statuses.append(verify_node(bounds,card["tree"],plan["maximum_rectangle_splits_per_path"]))
    need(all(statuses[:-1]) and (len(statuses)==len(order) or (statuses and not statuses[-1])),
         "all roots visited or first failure retained")
    certified = len(statuses)==len(order) and all(statuses)
    need(attempt["status"]==("certified" if certified else "open"),"all-profile target verdict")
    counts["attempted_roots"] += len(statuses)
    return certified,counts


def audit(plan,geometry,peak,span,offset,witness,result,marker):
    need(all(result[k]==v for k,v in marker.items()),"literal frozen identity")
    need(Q(geometry["pi_upper"])>pi_limit(),"independent upper enclosure of pi")
    outstanding = [row for row in witness["targets"] if row["status"]=="unresolved"]
    need(len(outstanding)==plan["expected_canonical_targets"]
         and sum(len(r["roles"]) for r in outstanding)==plan["expected_open_grid_cases"],"all original open grid roles")
    upper,counts = {},Counter()
    for old,row in zip(outstanding,result["targets"],strict=True):
        pair,base = old["pair"],Q(old["free_equivalent_stiffness"])
        need(row["pair"]==pair and row["roles"]==old["roles"],"same complement and periodic roles")
        w,m = map(Q,pair.split(":"))
        mapped = peak["proofs_by_pair"][pair]
        need(w==Q(mapped["interaction"]) and m==Q(mapped["lower_mean"]),"same regular-solution parameters")
        inherited, = (c for c in offset["targets"] if c["pair"]==pair and Q(c["free_equivalent_stiffness"])==base)
        hi = Q(next(v["free_critical_interval"][1] for v in span["views"].values() if v["pair"]==pair))
        attempts = row["attempts"]
        need(len(attempts) in (1,2),"bounded target attempts")
        for b,attempt in zip((base,base+(hi-base)*Q(plan["fallback_upper_fraction"])),attempts):
            need(b==Q(attempt["stiffness"]),"registered target stiffness")
            certified,tally = check_cover(plan,geometry,span["pairs"][pair],inherited,w,m,base,b,attempt)
            counts.update(tally)
            if certified:
                need(Q(old["certified_lower"])<b<hi and b==Q(attempts[-1]["stiffness"]),"new upper respects earlier bracket")
                upper[pair] = b
        need(pair in upper or len(attempts)==2,"fallback after unresolved target")
    need({k:Q(v) for k,v in result["certified_free_upper_by_pair"].items()}==upper,"same new upper bounds")
    for old,new in zip(witness["grid"],result["grid"],strict=True):
        need(all(old[k]==new[k] for k in ("case_id","view_id","b")),"same frozen grid role")
        pair = span["views"][old["view_id"]]["pair"]
        for mode,factor in (("free",1),("periodic",4)):
            field = f"{mode}_verdict"
            want = old[field]
            if pair in upper and factor*Q(old["b"])>=upper[pair]:
                need(want!=LOWER,"no contradiction with a competing profile")
                if want==OPEN:
                    counts[f"{mode}_resolved"] += 1
                want = UNIFORM
            need(new[field]==want,"exact grid verdict from the full-cover certificate")
    return {"status":"PASS","verified":dict(counts),"grid_rows_per_boundary":len(result["grid"])}
