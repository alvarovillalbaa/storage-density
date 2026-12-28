"""Verify exact energy and invariance under complement and periodic lift."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import ceil

from audit_peak import ln
from run_witness import LOWER, OPEN, UNIFORM, need


def pi_interval():
    return tuple(4*sum((-1)**i*x**(2*i+1)/(2*i+1) for x in (Q(1,2),Q(1,3)) for i in range(n)) for n in (46,47))


@lru_cache(maxsize=4096)
def mean_entropy(x,y):
    a,b = sorted((x,y))
    if a == b:
        return tuple(a*v for v in ln(a)) if a else (Q(0),Q(0))
    upper = [b*b*v for v in ln(b)]
    lower = [a*a*v for v in ln(a)] if a else (Q(0),Q(0))
    return tuple((v-lower[1-i])/(2*(b-a))-(a+b)/4 for i,v in enumerate(upper))


def integrals(w,mean,knots):
    need(knots[0][0] == 0 and knots[-1][0] == 1 and all(0<= y<=1 for _,y in knots),"admissible field")
    J,m = Q(0),Q(0)
    homogeneous = tuple(a+b+w*mean*(1-mean) for a,b in
                        zip(mean_entropy(mean,mean),mean_entropy(1-mean,1-mean),strict=True))
    terms = [Q(0),Q(0)]
    for (x,a),(y,b) in pairwise(knots):
        length = y-x
        need(length > 0,"ordered field")
        center = (a+b)/2
        mix = w*(center*(1-center)-(b-a)**2/12)
        m += length*center
        J += (b-a)**2/length
        f,g = mean_entropy(a,b),mean_entropy(1-a,1-b)
        for i in (0,1):
            terms[i] += length*(f[i]+g[i]+mix)
    need(m == mean and J > 0,"independent inventory and derivative")
    return (terms[0]-homogeneous[1],terms[1]-homogeneous[0]),J


def complement(field):
    return [(x,1-c) for x,c in field]


def periodic(field):
    return [(x/2,c) for x,c in field]+[(1-x/2,c) for x,c in reversed(field[:-1])]


def contains(saved,actual,label):
    lo,hi = map(Q,saved)
    need(lo <= actual[0] <= actual[1] <= hi,label)


def check_seed(plan,my_w,my_m,b,proof):
    need(0 <= proof["accepted_steps"] <= plan["maximum_relaxation_steps"],"bounded floating proposal")
    field = [tuple(map(Q,r)) for r in proof["knots"]]
    xs = {x for x,_ in field}
    segments = plan["uniform_mesh_segments"]
    need({Q(i,segments) for i in range(segments+1)} <= xs and len(field) <= segments+26,"registered mesh and knot budget")
    bulk,J = integrals(my_w,my_m,field)
    need(Q(proof["derivative_integral"]) == J,"matching squared derivative")
    need(integrals(my_w,1-my_m,complement(field)) == (bulk,J),"reflected composition has the same energy")
    lifted = periodic(field)
    need(lifted[0][1] == lifted[-1][1] and integrals(my_w,my_m,lifted) == (bulk,4*J)
         and integrals(my_w,1-my_m,complement(lifted)) == (bulk,4*J),"periodic lift and complement preserve inventory")
    contains(proof["bulk_excess_interval"],bulk,"independently enclosed bulk energy")
    lo,hi = pi_interval()
    excess = bulk[0]+b*J/(2*hi**2),bulk[1]+b*J/(2*lo**2)
    contains(proof["target_excess_interval"],excess,"independently enclosed target energy")
    zero = proof["zero_stiffness_interval"]
    if zero is not None:
        need(bulk[1] < 0,"certified positive tie stiffness")
        contains(zero,(-2*lo**2*bulk[1]/J,-2*hi**2*bulk[0]/J),"independently enclosed tie stiffness")
    return excess


def audit(plan,peak,full_span,previous,proposals,result,marker):
    need(all(result[k] == v for k,v in marker.items()),"literal frozen identity")
    open_cases = [row for row in previous["targets"] if row["status"] == "unresolved"]
    need(len(open_cases) == plan["expected_canonical_targets"]
         and sum(len(r["roles"]) for r in open_cases) == plan["expected_open_grid_cases"],"full open grid census")
    grid_by_case = {row["case_id"]:row for row in previous["grid"]}
    lower,tally = {},Counter()
    for case,record in zip(open_cases,result["targets"],strict=True):
        pair,b = case["pair"],Q(case["free_equivalent_stiffness"])
        need(record["pair"] == pair and record["roles"] == case["roles"] and Q(record["free_equivalent_stiffness"]) == b,
             "all source roles retained")
        view, = {grid_by_case[c]["view_id"] for c,_ in record["roles"]} & proposals.keys()
        lo,hi = map(Q,full_span["views"][view]["free_critical_interval"])
        w,m = map(Q,pair.split(":"))
        mapped = peak["proofs_by_pair"][pair]
        need(w == Q(mapped["interaction"]) and m == Q(mapped["lower_mean"]),"same functional parameters")
        attempts = record["attempts"]
        baselines = ["inherited",*plan["new_seed_high_fractions"]]
        need([a["seed"] for a in attempts] == baselines,"all registered seed attempts")
        excesses = [check_seed(plan,w,m,b,p) for p in attempts]
        candidates = [(Q(z[0]),i) for i,p in enumerate(attempts) if (z:=p["zero_stiffness_interval"]) is not None]
        best,index = max(candidates,default=(Q(0),None))
        units = plan["strict_stiffness_units"]
        chosen = max(lo,Q(ceil(best*units)-1,units))
        need(record["selected_attempt"] == index and Q(record["inherited_lower"]) == lo < hi
             and chosen == Q(record["certified_lower"]) < hi,"retained or raised lower bound")
        status = "lower_energy_field" if chosen >= b else "unresolved"
        need(record["status"] == status,"exact tested stiffness verdict")
        if status == "lower_energy_field" and lo < b:
            need(excesses[index][1] < 0,"selected field strictly beats uniform at the target")
        lower[pair] = chosen
        tally["verified_seed_profiles"] += len(attempts)
        tally["verified_lifts_and_complements"] += 3*len(attempts)
        tally["certified_targets"] += status == "lower_energy_field"
    need({k:Q(v) for k,v in result["certified_free_lower_by_pair"].items()} == lower,"all certified lower bounds")
    for old,new in zip(previous["grid"],result["grid"],strict=True):
        need(all(old[k] == new[k] for k in ("case_id","view_id","b")),"same frozen grid role")
        pair = full_span["views"][old["view_id"]]["pair"]
        for mode,factor in (("free",1),("periodic",4)):
            tag = f"{mode}_verdict"
            want = old[tag]
            if pair in lower and factor*Q(old["b"]) <= lower[pair]:
                need(want != UNIFORM,"no contradiction with uniform certificate")
                if want == OPEN:
                    tally[f"{mode}_resolved"] += 1
                want = LOWER
            need(new[tag] == want,"grid verdict matches proof")
    return {"status":"PASS","verified":dict(tally),"grid_rows_per_boundary":len(result["grid"])}
