"""Verify composition-cut proof chains and directly reconstruct all grid views."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache

from run_peak import LOWER, OPEN, UNIFORM, need


@lru_cache(maxsize=512)
def ln(x):
    if x < 1:
        lo, hi = ln(1/x)
        return -hi, -lo
    scale = 0
    while x >= 4:
        x /= 4
        scale += 1

    def series(value):
        z = (value-1)/(value+1)
        power, total = z, Q(0)
        for i in range(84):
            total += power/(2*i+1)
            power *= z*z
        return 2*total, 2*(total + power/(169*(1-z*z)))

    a, b = series(x)
    c, d = series(Q(4))
    return a+scale*c, b+scale*d


def pi_limit():
    # 4 (atan(1/2)+atan(1/3)) = pi. A positive final term is an upper bound.
    return 4*sum((-1)**i*x**(2*i+1)/(2*i+1) for x in (Q(1,2), Q(1,3)) for i in range(47))


def check_proof(pair, lower, plan):
    m, w = Q(pair["lower_mean"]), Q(pair["interaction"])
    proof = pair["proof"]
    b = Q(proof["stiffness"])
    need(lower < b < Q(pair["parent_upper"]), "strictly stronger positive upper certificate")
    stages = proof["stages"]
    need(1 <= len(stages) <= plan["maximum_peak_cuts_per_proof"] + 1, "bounded proof chain")
    probe = 1-m
    pi = Q(plan["pi_upper"])
    for i, stage in enumerate(stages):
        lo, hi = map(Q, stage["coefficient"])
        need(m < probe <= 1-m and Q(stage["entropy_probe"]) == probe, "matched composition restriction")
        # Form a tangent residual directly from three independent entropy
        # values/signs to distinguish the literal coefficient from the reducer.
        slopes = [ln(x) for x in (probe, 1-probe, m, 1-m)]
        for j, bound in enumerate((lo, hi)):
            relative = (probe*slopes[0][j] + (1-probe)*slopes[1][j]
                        - probe*slopes[2][1-j] - (1-probe)*slopes[3][1-j])
            coefficient = 2*relative/(probe-m)**2
            need(bound <= coefficient if j == 0 else coefficient <= bound, "directed entropy support enclosure")
        if i < len(stages)-1:
            p = Q(stage["next_peak"])
            need(3*m/2 <= p < probe and (p*plan["peak_lattice_denominator"]).denominator == 1,
                 "admissible rational composition cut")
            derivative_variance = 4*(p/m)**2*p/(9*(p-m))
            need(b * derivative_variance / pi**2 > 2*w-lo, "strict necessary-energy contradiction at cutoff")
            probe = p
    need("next_peak" not in stages[-1], "complete proof terminates in an all-field bound")
    if proof["terminal"] == "poincare":
        margin = b + lo - 2*w
        need(margin > 0 and list(map(Q, proof["margins"])) == [margin], "strict Poincare certificate")
    else:
        need(proof["terminal"] == "spectral", "recognized terminal certificate")
        spend = max(2*w - b - lo, Q(0))
        a = 1/(m*(1-m)) - hi - 2*spend
        c = 3*b - 3*spend
        need(a > 0 and c - (2*spend)**2/a > 0, "positive spectral form by Schur complement")
        need(list(map(Q, proof["margins"])) == [a, c, a*c-(2*spend)**2], "literal terminal margins")
    return len(stages)-1


def controls():
    # For m=1/10 and M=1/2 use a quadratic of width 3m/M which
    # reaches zero with zero slope. Its gradient energy realizes the
    # Cauchy bound. Integrate its moments directly.
    m, peak = Q(1,10), Q(1,2)
    width = 3*m/peak
    mass = width*peak/3
    j = 4*peak**2/(3*width)
    variance = width*peak**2/5 - m*m
    need(0 < width < 1 and mass == m and j == 4*peak**3/(9*m), "sharp gradient fixture")
    need(variance > 0 and j/variance >= 4*peak**3/(9*m*m*(peak-m)), "variance-ratio fixture")
    return 2


def audit(plan, parent, saved, marker):
    need(all(saved[k] == v for k,v in marker.items()), "same frozen peak-composition outcome")
    need(3 < pi_limit() < Q(plan["pi_upper"]) < 4, "independent rational pi bound")
    toy = controls()
    need(saved["views"].keys() == parent["views"].keys(), "complete inherited threshold identities")
    pairs = saved["proofs_by_pair"]
    paired = Counter()
    proof_stages = {}
    tightened = 0
    for name, old in parent["views"].items():
        new = saved["views"][name]
        lo, hi = map(Q, old["free_critical_interval"])
        m, w = Q(old["mean"]), Q(old["interaction"])
        cell = new["pair"]
        if lo < hi:
            p = min(m, 1-m)
            need(cell == f"{w}:{p}" and cell in pairs, "correct complementary threshold group")
            detail = pairs[cell]
            need(Q(detail["lower_mean"]) == p and Q(detail["interaction"]) == w and
                 Q(detail["parent_upper"]) == hi, "unchanged parent bounds for both compositions")
            paired[cell] += 1
            if detail["proof"] is not None:
                if cell not in proof_stages:
                    proof_stages[cell] = check_proof(detail, lo, plan)
                hi = Q(detail["proof"]["stiffness"])
                tightened += 1
        else:
            need(cell is None, "exact threshold stays exact")
        need(list(map(Q, new["free_critical_interval"])) == [lo, hi]
             and list(map(Q, new["periodic_critical_interval"])) == [lo/4, hi/4], "no inherited lower bound changed")
    need(set(paired) == set(pairs) and set(paired.values()) == {2}, "each off-center proof covers both reflections")
    counts = Counter()
    seen = set()
    for old, new in zip(parent["grid"], saved["grid"], strict=True):
        ident = new["case_id"]
        need(ident == old["case_id"] and ident not in seen and new["view_id"] == old["view_id"]
             and new["b"] == old["b"], "unchanged grid identity and stiffness")
        seen.add(ident)
        view = saved["views"][old["view_id"]]
        cell = view["pair"]
        for boundary, factor in (("free", 1), ("periodic", 4)):
            prior = old[f"{boundary}_verdict"]
            top = Q(view["free_critical_interval"][1])
            qualifies = cell in proof_stages and Q(old["b"])*factor >= top
            need(not qualifies or prior != LOWER, "no inherited lower-energy witness overridden")
            expected = UNIFORM if qualifies and prior == OPEN else prior
            need(new[f"{boundary}_verdict"] == expected, "literal classification of both boundary conditions")
            counts[f"{boundary}:{expected}"] += 1
            counts[f"{boundary}:new_uniform"] += expected != prior
    need(saved["counts"] == dict(counts), "same complete classification totals")
    return {"status": "PASS", "geometry_controls": toy, "threshold_views": len(saved["views"]),
            "complementary_pairs": len(pairs), "tightened_views": tightened, "peak_cuts": sum(proof_stages.values()),
            "terminal_energy_proofs": len(proof_stages), "grid_roles_per_boundary": len(seen), "counts": dict(counts)}
