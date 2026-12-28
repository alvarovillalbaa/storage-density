"""Positive entropy moments supply a global energy lower bound."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import record
VERSION = 'en02/global-energy/1.0.1'


def checked(pin):
    if record.sha(HERE / 'freeze.json') != pin:
        raise ValueError('refinement freeze pin')
    for name, digest in record.load(HERE / 'freeze.json')['files_sha256'].items():
        p = (HERE / name).resolve()
        if not p.is_relative_to(HERE) or record.sha(p) != digest:
            raise ValueError('refinement source mismatch')
    p = record.load(HERE / 'protocol.json'); record.checked(p['parent_freeze_sha256'])
    for name, key in [('study.json', 'parent_study_sha256'), ('audit.json', 'parent_audit_sha256')]:
        if record.sha(HERE.parent / 'results' / name) != p[key]:
            raise ValueError('parent outcome pin')
    return p


def polynomial(linear, degree, s, derivative=False):
    if degree < 2 or not 0 <= s <= F(1, 4):
        raise ValueError('moment polynomial domain')
    if derivative:
        return linear+sum((F(4**n, 2*(2*n-1))*s**(n-1) for n in range(2, degree+1)), F(0))
    return linear*s+sum((F(4**n, 2*n*(2*n-1))*s**n for n in range(2, degree+1)), F(0))


def minimize(linear, degree, bisections):
    lo, hi = F(0), F(1, 4)
    if polynomial(linear, degree, lo, True) >= 0:
        return {'status': 'MINIMUM_AT_ZERO', 'variance_bracket': ['0', '0'], 'polynomial_minimum_enclosure': ['0', '0']}
    if polynomial(linear, degree, hi, True) <= 0:
        value = str(polynomial(linear, degree, hi))
        return {'status': 'MINIMUM_AT_ONE_QUARTER', 'variance_bracket': ['1/4', '1/4'], 'polynomial_minimum_enclosure': [value, value]}
    for _ in range(bisections):
        mid = (lo+hi)/2
        if polynomial(linear, degree, mid, True) <= 0:
            lo = mid
        else:
            hi = mid
    lower = polynomial(linear, degree, lo)+polynomial(linear, degree, lo, True)*(hi-lo)
    upper = min(polynomial(linear, degree, lo), polynomial(linear, degree, hi))
    return {'status': 'UNIQUE_INTERIOR_POLYNOMIAL_MINIMUM', 'variance_bracket': [str(lo), str(hi)],
            'polynomial_minimum_enclosure': [str(lower), str(upper)]}


def run(p, pin):
    parent = record.load(HERE.parent / 'results/study.json'); certificates, profiles = [], []
    for source in parent['profiles']:
        linear = F(source['b_interval'][0])/2+2-F(source['w']); local = []
        for degree in p['degrees_in_variance']:
            c = {'parent_id': source['id'], 'degree': degree, 'linear_coefficient': str(linear), **minimize(linear, degree, p['root_bisections'])}
            certificates.append(c); local.append(F(c['polynomial_minimum_enclosure'][0]))
        lower = max(F(source['global_lower_energy']), *local); upper = F(source['parent_profile_energy_interval'][1])
        if lower > min(F(0), upper):
            raise ValueError('analytic/parent upper contradiction')
        profiles.append({'id': source['id'], 'w': source['w'], 'delta': source['delta'], 'b_interval': source['b_interval'],
            'parent_profile_energy_interval': source['parent_profile_energy_interval'], 'block_lower_energy': source['global_lower_energy'],
            'global_lower_energy': str(lower), 'best_admissible_upper_energy': str(min(F(0), upper)),
            'profile_suboptimality_gap_upper': str(upper-lower), 'global_energy_bracket_width': str(min(F(0), upper)-lower),
            'improved_over_block': lower > F(source['global_lower_energy']), 'fundamental_global_minimum_status': 'NOT_DETERMINED'})
    return {'version': VERSION, 'freeze_sha256': pin, 'parent_study_sha256': p['parent_study_sha256'], 'limits': p['limits'],
        'certificates': certificates, 'profiles': profiles, 'summary': {'profiles': len(profiles), 'polynomial_certificates': len(certificates),
        'profiles_improved_over_block': sum(c['improved_over_block'] for c in profiles),
        'interior_polynomial_minima': sum(c['status'] == 'UNIQUE_INTERIOR_POLYNOMIAL_MINIMUM' for c in certificates),
        'endpoint_polynomial_minima': sum(c['status'] != 'UNIQUE_INTERIOR_POLYNOMIAL_MINIMUM' for c in certificates), 'new_measurements': 0}}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('action', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True); p.add_argument('--study-sha256')
    a = p.parse_args(); protocol = checked(a.freeze_sha256); path = HERE / 'results/study.json'
    if a.action == 'replay' and (not a.study_sha256 or record.sha(path) != a.study_sha256):
        raise ValueError('refinement study pin')
    obj = run(protocol, a.freeze_sha256)
    if a.action == 'capture':
        record.write(path, obj)
    elif path.read_bytes() != record.encoded(obj):
        raise ValueError('refinement exact replay')
    print({'status': 'PASS', 'study_sha256': record.sha(path), 'summary': obj['summary']})
