"""Global lower energy bounds and finite suboptimality gaps,not minimizer identification."""
import argparse
from fractions import Fraction as F
import time
import bounds
import record


def run(protocol, freeze):
    began = time.monotonic(); parent = record.load(record.OWNER / protocol['parent_report'])
    eligible = [c for c in parent['cards'] if c['status'] == 'STATIONARY_BRANCH']; rows, profiles = [], []
    scale = protocol['integer_scale']
    if len(eligible) != protocol['eligible_parent_profiles']:
        raise ValueError('parent denominator')
    for card in eligible:
        w, b = F(card['w']), list(map(F, card['b'])); local = []
        for n, k in protocol['resolutions']:
            nodes, coefficient = bounds.coefficients(w, b[0], n, k, scale)
            dp = bounds.bellman(nodes, coefficient, n) if coefficient is not None else {'lower_integer': n*min(nodes), 'levels': [], 'terminal_sum_range': None, 'minimizing_terminal': None, 'terminal_states': 0}
            lower = F(dp['lower_integer'], scale)
            row = {'id': card['id']+':N'+str(n)+':K'+str(k), 'parent_id': card['id'], 'w': card['w'], 'b_interval': card['b'],
                'blocks': n, 'bins': k, 'node_lower_integers': nodes, 'pair_lower_integer': coefficient,
                'status': 'COERCIVE_BLOCK_RELAXATION' if coefficient is not None else 'BULK_ONLY_NONCOERCIVE_GRID',
                'global_lower_energy': str(lower), **dp}
            rows.append(row); local.append(lower)
            if time.monotonic()-began > protocol['phase_wall_seconds']:
                raise ValueError('phase wall cap')
        lower = max(local); upper = F(card['energy_change'][1])
        if lower > min(F(0), upper):
            raise ValueError('lower/upper energy contradiction')
        profiles.append({'id': card['id'], 'w': card['w'], 'delta': card['delta'], 'b_interval': card['b'],
            'parent_profile_energy_interval': card['energy_change'], 'global_lower_energy': str(lower),
            'best_admissible_upper_energy': str(min(F(0), upper)), 'profile_suboptimality_gap_upper': str(upper-lower),
            'global_energy_bracket_width': str(min(F(0), upper)-lower),
            'fundamental_global_minimum_status': 'NOT_DETERMINED'})
    refusals = [{'id': c['id'], 'status': c['status']} for c in parent['cards'] if c['status'] != 'STATIONARY_BRANCH']
    summary = {'parent_cards': len(parent['cards']), 'eligible_profiles': len(profiles), 'source_family_refusals': len(refusals),
        'relaxation_rows': len(rows), 'coercive_rows': sum(r['pair_lower_integer'] is not None for r in rows),
        'bulk_only_rows': sum(r['pair_lower_integer'] is None for r in rows),
        'Bellman_level_digests': sum(len(r['levels']) for r in rows),
        'Bellman_finite_states': sum(l['finite_states'] for r in rows for l in r['levels']), 'new_measurements': 0}
    return {'version': record.VERSION, 'freeze_sha256': freeze, 'parent_report_sha256': record.sha(record.OWNER / protocol['parent_report']),
        'rows': rows, 'profiles': profiles, 'source_family_refusals': refusals, 'summary': summary, 'limits': protocol['limits']}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('action', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True); p.add_argument('--study-sha256')
    a = p.parse_args(); protocol = record.checked(a.freeze_sha256); path = record.STAGE / 'results/study.json'
    if a.action == 'replay' and (not a.study_sha256 or record.sha(path) != a.study_sha256):
        raise ValueError('external study pin mismatch')
    result = run(protocol, a.freeze_sha256); data = record.encoded(result)
    if len(data) > protocol['maximum_report_bytes']:
        raise ValueError('report byte cap')
    if a.action == 'capture':
        record.write(path, result)
    elif path.read_bytes() != data:
        raise ValueError('exact first-report replay mismatch')
    print({'status': 'PASS', 'study_sha256': record.sha(path), 'summary': result['summary']})
