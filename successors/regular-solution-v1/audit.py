"""Independent magnetization roots, Mercator certificates and Decimal100 audit.

No primary thermodynamic or study module is imported.
"""
import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
import record


def need(x, label):
    if not x: raise ValueError(label)


def dec(q): return D(q.numerator)/D(q.denominator)
def plus(a, b): return [a[0]+b[0], a[1]+b[1]]
def times(a, b):
    values = [x*y for x in a for y in b]; return [min(values), max(values)]


@lru_cache(maxsize=1024)
def independent_log(q):
    need(q > 0, 'Mercator positive domain'); r, k = q, 0; base = Q(3, 2)
    while r < 1: r *= base; k -= 1
    while r >= base: r /= base; k += 1
    def series(u):
        total = sum(((-1)**(n+1)*u**n/Q(n) for n in range(1, 129)), Q(0))
        return [total, total+u**129/Q(129)]
    a, b = series(r-1), series(Q(1, 2)); b = [k*b[0], k*b[1]] if k >= 0 else [k*b[1], k*b[0]]
    return plus(a, b)


def rational_mu(x, w):
    l = independent_log(x/(1-x)); return [v+w*(1-2*x) for v in l]


def reference_root(w):
    # Positive magnetization root; zero root is excluded analytically.
    with localcontext() as ctx:
        ctx.prec = 100; wd = dec(w); low, high = D('1e-30'), 1-D('1e-30')
        for _ in range(160):
            if high-low < D('1e-36'): break
            m = (low+high)/2; value = ((1+m)/(1-m)).ln()-wd*m
            if value < 0: low = m
            else: high = m
        a = ((1-(low+high)/2)/2).quantize(D('1e-28')); pad = D('1e-28')
        result = [Q(a-pad), Q(a+pad)]
    need(rational_mu(result[0], w)[1] < 0 < rational_mu(result[1], w)[0], 'independent rational root bracket')
    return result


def reference_minimum(bracket, w):
    lo, hi = bracket
    logx = [independent_log(lo)[0], independent_log(hi)[1]]
    logother = [independent_log(1-hi)[0], independent_log(1-lo)[1]]
    a = times([lo, hi], logx); b = times([1-hi, 1-lo], logother)
    return plus(plus(a, b), [w*lo*(1-lo), w*hi*(1-hi)])


def interval(value, expected=None, bits=64, maximum=Q(1, 10**15)):
    need(isinstance(value, list) and len(value) == 2 and all(type(q) is Q for q in value), 'typed interval')
    need(0 <= value[1]-value[0] <= maximum and all((v*2**bits).denominator == 1 for v in value), 'bounded outward interval')
    if expected is not None: need(value[0] <= expected <= value[1], 'Decimal100 value outside enclosure')


def f_decimal(x, w):
    if x in [0, 1]: return D(0)
    x = min(x, 1-x); z = dec(x)
    return z*z.ln()+(1-z)*(1-z).ln()+dec(w)*z*(1-z)


def mu_decimal(x, w):
    if x == Q(1, 2): return D(0)
    z = dec(x); return (z/(1-z)).ln()+dec(w)*(1-2*z)


def check_profile(p, w, protocol):
    need(set(p) == {'w', 'status', 'binodal', 'spinodal', 'minimum_certificate', 'queries'} and p['w'] == w, 'profile fields/identity')
    if w <= 2:
        need(p == {'w': w, 'status': 'CONVEX_HOMOGENEOUS', 'binodal': None, 'spinodal': None, 'minimum_certificate': None, 'queries': []}, 'convex profile')
        return None, None
    need(p['status'] == 'BULK_TWO_PHASE_HULL', 'nonconvex profile status')
    lo, hi = Q(protocol['binodal_initial_lower']), Q(protocol['binodal_initial_upper']); qs = p['queries']
    need(len(qs) >= 2, 'root queries missing')
    for index, q in enumerate(qs):
        x = lo if index == 0 else hi if index == 1 else (lo+hi)/2
        need(set(q) == {'x', 'mu_interval', 'sign'} and q['x'] == x, 'bisection query identity')
        interval(q['mu_interval'], Q(mu_decimal(x, w)), 90, Q(1, 2**80))
        expected_sign = 'NEGATIVE' if mu_decimal(x, w) < 0 else 'POSITIVE'
        need(q['sign'] == expected_sign and (q['mu_interval'][1] < 0 if expected_sign == 'NEGATIVE' else q['mu_interval'][0] > 0), 'root sign')
        if index == 0: need(expected_sign == 'NEGATIVE', 'initial lower sign')
        elif index == 1: need(expected_sign == 'POSITIVE', 'initial upper sign')
        else:
            need(hi-lo > Q(protocol['binodal_width_max']), 'extra root step')
            if expected_sign == 'NEGATIVE': lo = x
            else: hi = x
    need(p['binodal'] == [[lo, hi], [1-hi, 1-lo]] and hi-lo <= Q(protocol['binodal_width_max']), 'binodal and symmetry')
    need(rational_mu(lo, w)[1] < 0 < rational_mu(hi, w)[0], 'Mercator primary endpoint certificates')
    own = reference_root(w); need(lo <= own[0] < own[1] <= hi, 'independent magnetization root containment')
    cert = p['minimum_certificate']; need(set(cert) == {'midpoint_x', 'midpoint_free_energy', 'absolute_mu_bound', 'minimum_free_energy'}, 'minimum certificate fields')
    midpoint = (lo+hi)/2; need(cert['midpoint_x'] == midpoint, 'minimum midpoint')
    interval(cert['midpoint_free_energy'], Q(f_decimal(midpoint, w)), 90, Q(1, 2**80))
    m = cert['absolute_mu_bound']; need(type(m) is Q and m >= 0, 'derivative bound type')
    # Independent monotone endpoints bound the logarithm and linear term separately.
    # Reconstruct the natural interval using the alternate logarithm kernel.
    natural_lo = independent_log(lo/(1-lo))[0]+w*(1-2*hi)
    natural_hi = independent_log(hi/(1-hi))[1]+w*(1-2*lo)
    need(m >= max(abs(natural_lo), abs(natural_hi)), 'certified mean-value derivative bound')
    minimum = cert['minimum_free_energy']; interval(minimum)
    need(minimum[0] <= cert['midpoint_free_energy'][0]-m*(hi-lo)/2 and minimum[1] >= cert['midpoint_free_energy'][1], 'minimum mean-value enclosure')
    independent_minimum = reference_minimum(own, w)
    need(minimum[0] <= independent_minimum[0] <= independent_minimum[1] <= minimum[1], 'Mercator minimum containment')
    sqrt = (1-2/dec(w)).sqrt(); spin = [(1-sqrt)/2, (1+sqrt)/2]
    for observed, value in zip(p['spinodal'], spin, strict=True): interval(observed, Q(value))
    need(p['spinodal'][1] == [1-p['spinodal'][0][1], 1-p['spinodal'][0][0]], 'spinodal symmetry')
    return own, independent_minimum


def validate(study, freeze):
    protocol = record.checked(freeze); inputs = record.load(record.HERE/'inputs.json')
    need(set(study) == {'version', 'freeze_sha256', 'source_binding_sha256', 'status', 'profiles', 'states', 'work', 'counts', 'new_measurements',
        'physical_chemistry_or_OCV_identified', 'physical_validation', 'kinetics_or_hysteresis_modeled', 'full_cell_or_pack_energy_predicted', 'operating_authority'}, 'study fields')
    need(study['version'] == record.VERSION and study['freeze_sha256'] == freeze and study['source_binding_sha256'] == record.sha(record.HERE/'source-binding.json') and study['status'] == 'PASS', 'study binding')
    need(type(study['new_measurements']) is int and study['new_measurements'] == 0 and study['operating_authority'] == 'none', 'evidence/authority')
    need(all(study[k] is False for k in ['physical_chemistry_or_OCV_identified', 'physical_validation', 'kinetics_or_hysteresis_modeled', 'full_cell_or_pack_energy_predicted']), 'qualification fields')
    ws = list(map(Q, inputs['interaction_w'])); grid = inputs['composition_grid']; start, stop = grid['integer_numerators']
    xs = sorted({Q(i, grid['uniform_denominator']) for i in range(start, stop+1)}|set(map(Q, grid['additional'])))
    need(len(study['profiles']) == len(ws) and len(study['states']) == len(ws)*len(xs), 'complete profile/state coverage')
    references = {}; profiles = {}; checks = 0
    with localcontext() as ctx:
        ctx.prec = 100
        for p, w in zip(study['profiles'], ws, strict=True):
            root, minimum = check_profile(p, w, protocol); references[w] = (root, minimum); profiles[w] = p
        for observed, (w, x) in zip(study['states'], [(w, x) for w in ws for x in xs], strict=True):
            need(set(observed) == {'w', 'x', 'location', 'homogeneous_free_energy', 'equilibrium_free_energy', 'homogeneous_mu', 'equilibrium_mu',
                'homogeneous_reduced_voltage', 'equilibrium_reduced_voltage', 'homogeneous_curvature', 'curvature_status', 'convexification_gap',
                'alpha_fraction', 'lever_endpoint_checks', 'gap_status'}, 'state fields')
            need(observed['w'] == w and observed['x'] == x, 'state identity/order')
            p = profiles[w]; root, minimum = references[w]; a = None if root is None else dec((root[0]+root[1])/2)
            coexist = a is not None and a < dec(x) < 1-a
            loc = 'TWO_PHASE_LEVER_RULE' if coexist else 'HOMOGENEOUS_EQUILIBRIUM'; need(observed['location'] == loc, 'equilibrium phase')
            f, mu = f_decimal(x, w), mu_decimal(x, w); minimum_point = None if minimum is None else dec((minimum[0]+minimum[1])/2)
            hull = minimum_point if coexist else f
            interval(observed['homogeneous_free_energy'], Q(f)); interval(observed['homogeneous_mu'], Q(mu))
            interval(observed['equilibrium_free_energy'], Q(hull)); interval(observed['equilibrium_mu'], Q(0) if coexist else Q(mu))
            need(observed['homogeneous_reduced_voltage'] == [-observed['homogeneous_mu'][1], -observed['homogeneous_mu'][0]], 'homogeneous voltage sign')
            need(observed['equilibrium_reduced_voltage'] == [-observed['equilibrium_mu'][1], -observed['equilibrium_mu'][0]], 'equilibrium voltage sign')
            curvature = 1/(x*(1-x))-2*w; need(observed['homogeneous_curvature'] == curvature and observed['curvature_status'] == ('POSITIVE' if curvature > 0 else 'NEGATIVE' if curvature < 0 else 'ZERO'), 'curvature')
            if coexist:
                need(observed['equilibrium_mu'] == [0, 0] and observed['equilibrium_free_energy'] == p['minimum_certificate']['minimum_free_energy'], 'shared plateau value')
                gap = [observed['homogeneous_free_energy'][0]-observed['equilibrium_free_energy'][1], observed['homogeneous_free_energy'][1]-observed['equilibrium_free_energy'][0]]
                need(observed['convexification_gap'] == gap and gap[0] > 0 and observed['gap_status'] == 'POSITIVE', 'positive gap')
                lever = observed['alpha_fraction']; need(isinstance(lever, list) and len(lever) == 2 and 0 < lever[0] <= lever[1] < 1 and lever[1]-lever[0] <= Q(protocol['lever_fraction_interval_width_max']), 'lever bounds')
                exact_ref = (1-a-dec(x))/(1-2*a); need(lever[0] <= Q(exact_ref) <= lever[1], 'independent lever reference')
                expected_checks = []
                for endpoint in p['binodal'][0]:
                    f_alpha = (1-endpoint-x)/(1-2*endpoint)
                    expected_checks.append({'alpha_x': endpoint, 'beta_x': 1-endpoint, 'alpha_fraction': f_alpha,
                        'composition_residual': f_alpha*endpoint+(1-f_alpha)*(1-endpoint)-x})
                need(observed['lever_endpoint_checks'] == expected_checks and all(c['composition_residual'] == 0 for c in expected_checks), 'exact conserved lever identities')
            else:
                need(observed['convexification_gap'] == [0, 0] and observed['gap_status'] == 'ZERO' and observed['alpha_fraction'] is None and observed['lever_endpoint_checks'] == [], 'single-phase nulls')
                need(observed['equilibrium_free_energy'] == observed['homogeneous_free_energy'] and observed['equilibrium_mu'] == observed['homogeneous_mu'], 'same homogeneous equilibrium')
            checks += 1
        expected_work_keys = [(w, a, b) for w in ws for a, b in combinations(map(Q, inputs['work_anchor_compositions']), 2)]
        need(len(study['work']) == len(expected_work_keys), 'complete work coverage')
        for observed, (w, x1, x2) in zip(study['work'], expected_work_keys, strict=True):
            need(set(observed) == {'w', 'x1', 'x2', 'endpoint_locations', 'homogeneous_shape_work', 'equilibrium_shape_work', 'equilibrium_minus_homogeneous', 'change_status', 'reference_voltage_and_site_inventory_unspecified'}, 'work fields')
            need((observed['w'], observed['x1'], observed['x2']) == (w, x1, x2) and observed['reference_voltage_and_site_inventory_unspecified'] is True, 'work identity/boundary')
            root, minimum = references[w]; a = None if root is None else dec((root[0]+root[1])/2); fmin = None if minimum is None else dec((minimum[0]+minimum[1])/2)
            f1, f2 = f_decimal(x1, w), f_decimal(x2, w)
            inside1, inside2 = (a is not None and a < dec(x) < 1-a for x in [x1, x2])
            need(observed['endpoint_locations'] == ['TWO_PHASE_LEVER_RULE' if inside else 'HOMOGENEOUS_EQUILIBRIUM' for inside in [inside1, inside2]], 'work phases')
            hom = D(0) if x1+x2 == 1 else f1-f2
            eq = D(0) if x1+x2 == 1 or inside1 and inside2 else (fmin if inside1 else f1)-(fmin if inside2 else f2)
            change = D(0) if x1+x2 == 1 or not inside1 and not inside2 else (f2-f1) if inside1 and inside2 else (f2-fmin if inside2 else -(f1-fmin))
            for key, value in [('homogeneous_shape_work', hom), ('equilibrium_shape_work', eq), ('equilibrium_minus_homogeneous', change)]: interval(observed[key], Q(value), maximum=Q(1, 10**14))
            status = 'ZERO' if change == 0 else 'POSITIVE' if change > 0 else 'NEGATIVE'
            need(observed['change_status'] == status, 'work change status')
            if status == 'ZERO': need(observed['equilibrium_minus_homogeneous'] == [0, 0], 'exact correlated zero')
    counts = {'profiles': len(ws), 'states': checks, 'work_segments': len(study['work']),
        'profile_statuses': dict(Counter(p['status'] for p in study['profiles'])), 'equilibrium_locations': dict(Counter(s['location'] for s in study['states'])),
        'homogeneous_curvature_signs': dict(Counter(s['curvature_status'] for s in study['states'])), 'gap_statuses': dict(Counter(s['gap_status'] for s in study['states'])),
        'work_change_statuses': dict(Counter(w['change_status'] for w in study['work'])), 'binodal_queries': sum(len(p['queries']) for p in study['profiles']),
        'lever_endpoint_identities': sum(len(s['lever_endpoint_checks']) for s in study['states']),
        'positive_gap_with_identical_zero_potential': sum(s['gap_status'] == 'POSITIVE' and s['homogeneous_mu'] == [0, 0] for s in study['states'])}
    need(study['counts'] == counts, 'complete count identities')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'counts': counts,
        'independent_magnetization_roots': len([w for w in ws if w > 2]), 'rational_Mercator_root_endpoint_certificates': 4*len([w for w in ws if w > 2]),
        'Decimal100_states': checks, 'Decimal100_work_segments': len(study['work']), 'primary_physics_or_study_imported': False,
        'formal_proof_assistant': False, 'physical_validation': False}


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args(); path = record.HERE/'results/audit.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first audit')
    need(record.sha(record.HERE/'results/study.json') == a.study_sha256, 'external study mismatch')
    if a.mode == 'replay': need(record.sha(path) == a.audit_sha256, 'external audit mismatch')
    result = dict(validate(record.load(record.HERE/'results/study.json'), a.freeze_sha256), study_sha256=a.study_sha256)
    if a.mode == 'capture': record.write(path, result)
    else: need(path.read_bytes() == record.encoded(result), 'exact audit replay')
    print({'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
