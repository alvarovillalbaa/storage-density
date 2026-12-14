"""Direct derivative/support checks,without the refinement root finder."""
import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import record


def evaluate(a, degree, s):
    value, slope, power = a*s, a, s
    for n in range(2, degree+1):
        coefficient = Q(4**n, (2*n)*(2*n-1))
        slope += n*coefficient*power; power *= s; value += coefficient*power
    return value, slope


def verify(report, pin, study_pin):
    if record.sha(HERE / 'freeze.json') != pin:
        raise ValueError('audit refinement freeze pin')
    for name, digest in record.load(HERE / 'freeze.json')['files_sha256'].items():
        path = (HERE / name).resolve()
        if not path.is_relative_to(HERE) or record.sha(path) != digest:
            raise ValueError('audit refinement frozen source')
    p = record.load(HERE / 'protocol.json'); record.checked(p['parent_freeze_sha256'])
    if record.sha(HERE.parent / 'results/study.json') != p['parent_study_sha256'] or record.sha(HERE.parent / 'results/audit.json') != p['parent_audit_sha256']:
        raise ValueError('audit parent pins')
    parent = record.load(HERE.parent / 'results/study.json'); profiles = []
    if report['limits'] != p['limits'] or len(report['certificates']) != 57:
        raise ValueError('analytic scope/denominator')
    for i, source in enumerate(parent['profiles']):
        a = Q(source['b_interval'][0])/2+2-Q(source['w']); values = []
        for j, degree in enumerate(p['degrees_in_variance']):
            c = report['certificates'][3*i+j]; lo, hi = map(Q, c['variance_bracket']); lower, upper = map(Q, c['polynomial_minimum_enclosure'])
            if (c['parent_id'], c['degree'], c['linear_coefficient']) != (source['id'], degree, str(a)) or not 0 <= lo <= hi <= Q(1, 4):
                raise ValueError('analytic certificate identity/domain')
            if c['status'] == 'MINIMUM_AT_ZERO':
                valid = lo == hi == lower == upper == 0 and a >= 0
            elif c['status'] == 'MINIMUM_AT_ONE_QUARTER':
                v, d = evaluate(a, degree, Q(1, 4)); valid = lo == hi == Q(1, 4) and lower == upper == v and d <= 0
            else:
                v, d = evaluate(a, degree, lo); u, e = evaluate(a, degree, hi)
                valid = (c['status'] == 'UNIQUE_INTERIOR_POLYNOMIAL_MINIMUM' and hi-lo == Q(1, 4*2**p['root_bisections'])
                         and d <= 0 <= e and lower == v+d*(hi-lo) and upper == min(v, u))
            if not valid:
                raise ValueError('invalid convex polynomial lower certificate')
            values.append(lower)
        lower, upper = max(Q(source['global_lower_energy']), *values), Q(source['parent_profile_energy_interval'][1])
        profiles.append({'id': source['id'], 'w': source['w'], 'delta': source['delta'], 'b_interval': source['b_interval'],
            'parent_profile_energy_interval': source['parent_profile_energy_interval'], 'block_lower_energy': source['global_lower_energy'],
            'global_lower_energy': str(lower), 'best_admissible_upper_energy': str(min(Q(0), upper)),
            'profile_suboptimality_gap_upper': str(upper-lower), 'global_energy_bracket_width': str(min(Q(0), upper)-lower),
            'improved_over_block': lower > Q(source['global_lower_energy']), 'fundamental_global_minimum_status': 'NOT_DETERMINED'})
    summary = {'profiles': len(profiles), 'polynomial_certificates': 57, 'profiles_improved_over_block': sum(c['improved_over_block'] for c in profiles),
        'interior_polynomial_minima': sum(c['status'] == 'UNIQUE_INTERIOR_POLYNOMIAL_MINIMUM' for c in report['certificates']),
        'endpoint_polynomial_minima': sum(c['status'] != 'UNIQUE_INTERIOR_POLYNOMIAL_MINIMUM' for c in report['certificates']), 'new_measurements': 0}
    expected = {'version': p['version'], 'freeze_sha256': pin, 'parent_study_sha256': p['parent_study_sha256'], 'limits': p['limits'],
                'certificates': report['certificates'], 'profiles': profiles, 'summary': summary}
    if report != expected:
        raise ValueError('analytic complete report mismatch')
    return {'status': 'PASS', 'version': p['version'], 'freeze_sha256': pin, 'study_sha256': study_pin,
            'summary': summary, 'direct_convex_support_certificates_checked': 57, 'root_finder_imported': False,
            'shared_positive_entropy_and_Poincare_Jensen_theory': True, 'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('action', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args(); study = HERE / 'results/study.json'; path = HERE / 'results/audit.json'
    if record.sha(study) != a.study_sha256:
        raise ValueError('analytic audit study pin')
    if a.action == 'replay' and (not a.audit_sha256 or record.sha(path) != a.audit_sha256):
        raise ValueError('analytic audit pin')
    obj = verify(record.load(study), a.freeze_sha256, a.study_sha256)
    if a.action == 'capture':
        record.write(path, obj)
    elif path.read_bytes() != record.encoded(obj):
        raise ValueError('analytic exact audit replay')
    print({'status': 'PASS', 'audit_sha256': record.sha(path), 'summary': obj['summary']})
