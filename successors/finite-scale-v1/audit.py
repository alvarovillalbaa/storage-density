"""Independent complete covers, period bounds, scales and source-role audit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
import independent as ind
import record


def compare(outer, inner, where='report'):
    if isinstance(inner, (tuple, list)) and len(inner) == 2 and all(isinstance(x, Q) for x in inner):
        assert isinstance(outer, (tuple, list)) and len(outer) == 2, where
        a, b = map(Q, outer)
        assert a <= inner[0] <= inner[1] <= b, where
        return 1
    if isinstance(inner, dict):
        assert isinstance(outer, dict) and set(outer) == set(inner), where
        return sum(compare(outer[k], v, where+'/'+k) for k, v in inner.items())
    if isinstance(inner, (tuple, list)):
        assert isinstance(outer, (tuple, list)) and len(outer) == len(inner), where
        return sum(compare(a, b, where+'/'+str(i)) for i, (a, b) in enumerate(zip(outer, inner, strict=True)))
    expected = record.pack(inner)
    assert outer == expected and type(outer) is type(expected), where
    return 0


def job_check(row, tape, job_id, w, delta, source, p, cache):
    assert 0 < delta[0] <= delta[1] < Q(1, 2)
    assert row['job_id'] == tape['job_id'] == job_id
    assert row['w'] == str(w) and list(map(Q, row['delta'])) == list(delta)
    assert row['source_sha256'] == record.digest(source)
    key = w, delta
    if key not in cache:
        cache[key] = {'constants': ind.coefficients(w, delta), 'cells': {}}
    values = cache[key]
    constants = values['constants']
    compare(row['constants'], constants, 'constants')
    cells = tape['leaves']
    assert 0 < len(cells) == row['leaves'] <= p['maximum_cells_per_job']
    assert Q(cells[0][0]) == 0 and Q(cells[-1][1]) == 1
    primary_lo = primary_hi = inner_lo = inner_hi = Q(0)
    last = Q(0)
    for cell in cells:
        assert len(cell) == 4
        left, right, lo, hi = map(Q, cell)
        assert left == last and 0 <= left < right <= 1 and 0 < lo <= hi
        # Dyadic aligned descendants of the fixed 16-cell initial cover.
        width = right-left
        assert width.numerator == 1 and width.denominator & (width.denominator-1) == 0
        assert p['initial_cells'] <= width.denominator <= p['initial_cells']*2**p['maximum_depth']
        assert (left/width).denominator == 1
        assert hi-lo <= Q(p['local_relative_period_target'])*lo
        leaf_key = left, right
        if leaf_key not in values['cells']:
            values['cells'][leaf_key] = ind.leaf(w, delta, constants, left, right)
        inner = values['cells'][leaf_key]
        assert lo <= inner[0] <= inner[1] <= hi
        primary_lo += lo
        primary_hi += hi
        inner_lo += inner[0]
        inner_hi += inner[1]
        last = right
    J = inner_lo, inner_hi
    assert primary_hi-primary_lo <= Q(p['local_relative_period_target'])*primary_lo
    carriedJ = tuple(map(Q, row['J']))
    n = 2**112
    expected_primary = Q((primary_lo*n).__floor__(), n), Q((primary_hi*n).__ceil__(), n)
    assert carriedJ == expected_primary
    b = tuple(map(Q, row['b']))
    assert (b[1]-b[0])/b[0] <= Q(p['maximum_stiffness_relative_enclosure'])
    expected = ind.scale(w, J)
    gate = (w-2)/2
    classification = 'GLOBAL_MINIMUM_BY_REFLECTION' if b[0] >= gate else 'BELOW_REFLECTION_GATE_CLASS_ONLY' if b[1] < gate else 'UNRESOLVED_REFLECTION_GATE'
    expected.update({'global_status': classification})
    result = {'job_id': job_id, 'w': str(w), 'delta': delta, 'source_sha256': record.digest(source),
        'constants': constants, 'leaves': len(cells), 'upper_linear_threshold_strict_by_theory': True, **expected}
    compare(row, result, job_id)
    return result, len(cells)


def evaluate(report, tape, pin, sources=None, cache=None, progress=False):
    p = record.checked(pin)
    parent, branch, reflection, states = record.source() if sources is None else sources
    if cache is None:
        cache = {}
    assert report['tape'] == record.tape(tape, 'replay')
    assert len(report['jobs']) == len(tape['jobs']) == 67
    assert len(report['finite_roles']) == 60 and len(report['legacy_roles']) == 42
    jobs, finite, old = [], [], []
    cells_checked = 0
    index = 0
    for source in parent['roles']:
        base = {'role_id': source['role_id'], 'source_sha256': record.digest(source), 'w': source['w'], 'q': source['q'], 'rho': source['rho']}
        if source['endpoint'] is None:
            finite.append({**base, 'status': 'INFINITE_LIMIT_NO_FINITE_PERIOD', 'job_id': None, 'b_limit': '0', 'epsilon_limit': '0',
                'unit_domain_width_limit': '0', 'quantile_position_limits': ['1/2', '1/2'], 'finite_positive_b_profile_claimed': False})
            continue
        delta = tuple(map(Q, source['endpoint']['amplitude_interval']))
        row, count = job_check(report['jobs'][index], tape['jobs'][index], 'finite:'+source['role_id'], Q(source['w']), delta, source, p, cache)
        index += 1
        cells_checked += count
        if progress:
            print(json.dumps({'period_jobs_audited': index, 'cells_audited': cells_checked}), flush=True)
        jobs.append(row)
        epsilon, I = row['epsilon'], tuple(map(Q, source['width_over_epsilon']))
        width = epsilon[0]*I[0], epsilon[1]*I[1]
        carried = report['finite_roles'][len(finite)]
        outer_width = tuple(map(Q, carried['unit_domain_width']))
        assert 0 < outer_width[0] <= outer_width[1] < 1
        assert (outer_width[1]-outer_width[0])/outer_width[0] <= Q(p['maximum_width_relative_enclosure'])
        finite.append({**base, 'status': 'FINITE_SPATIAL_SCALE_ENCLOSED', 'job_id': row['job_id'],
            'unit_domain_width': width, 'left_quantile_position': ((1-width[1])/2, (1-width[0])/2),
            'right_quantile_position': ((1+width[0])/2, (1+width[1])/2),
            'finite_to_wall_width_ratio': source['finite_to_wall_width_ratio'], 'physical_length_identified': False})
    for card in branch['cards']:
        base = {'card_id': card['id'], 'source_sha256': record.digest(card), 'source_status': card['status']}
        if not card['replications']:
            assert card['status'] == 'NO_SYMMETRIC_MONOTONE_ORBIT'
            old.append({**base, 'status': 'NO_SOURCE_SYMMETRIC_ORBIT', 'job_id': None})
            continue
        delta = Q(card['delta'])
        carried = report['jobs'][index]
        row, count = job_check(carried, tape['jobs'][index], 'legacy:'+card['id'], Q(card['w']), (delta, delta), card, p, cache)
        index += 1
        cells_checked += count
        if progress:
            print(json.dumps({'period_jobs_audited': index, 'cells_audited': cells_checked}), flush=True)
        jobs.append(row)
        newJ, oldJ, newb, oldb = [tuple(map(Q, v)) for v in [carried['J'], card['J'], carried['b'], card['b']]]
        assert max(newJ[0], oldJ[0]) <= min(newJ[1], oldJ[1]) and max(newb[0], oldb[0]) <= min(newb[1], oldb[1])
        old.append({**base, 'status': 'LEGACY_PERIOD_REENCLOSED', 'job_id': row['job_id'], 'old_J': card['J'], 'old_b': card['b'],
            'J_overlap': True, 'b_overlap': True, 'new_J_strictly_narrower': newJ[1]-newJ[0] < oldJ[1]-oldJ[0], 'old_classification_rewritten': False})
    assert index == 67 and cells_checked <= p['maximum_total_cells']
    counts = {'period_jobs': len(jobs), 'finite_source_roles': len(finite), 'finite_scales': 48, 'infinite_limit_roles': 12,
        'legacy_cards': len(old), 'legacy_period_controls': 19, 'legacy_no_orbit_roles': 23, 'quadrature_cells': cells_checked,
        'finite_global_statuses': dict(Counter(j['global_status'] for j in jobs[:48])),
        'legacy_global_statuses': dict(Counter(j['global_status'] for j in jobs[48:])),
        'legacy_narrower_J_intervals': sum(v.get('new_J_strictly_narrower', False) for v in old),
        'source_old_quantile_roles_preserved': len(parent['old_quantile_roles']), 'source_views': len(states['views']), 'source_state_labels': len(states['source_states'])}
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS, 'counts': counts,
        'jobs': jobs, 'finite_roles': finite, 'legacy_roles': old, 'tape': report['tape'],
        'source_branch_cards_sha256': record.digest(branch['cards']), 'source_reflection_sha256': record.digest(reflection),
        'source_views_sha256': record.digest(states['views']), 'source_states_sha256': record.digest(states['source_states']),
        'units': p['units'], 'limits': p['limits'], 'physical_length_identified': False, 'physical_validation': False,
        'new_measurements': 0, 'native_admission': False, 'operating_authority': 'none'}
    containments = compare(report, expected)
    return {'counts': counts, 'interval_containments': containments, 'period_cells_independently_rebuilt': cells_checked,
        'primary_adaptive_search_rerun': False, 'finite_coordinates_checked': 96}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    assert record.sha(record.HERE/'results/study.json') == args.study_sha256
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in [record.HERE/'kernel.py', record.HERE/'study.py'] for m in list(sys.modules.values()))
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256})
    r = record.load(record.HERE/'results/study.json')
    checked = evaluate(r, record.read_tape(r['tape']), args.freeze_sha256, progress=True)
    result = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': args.freeze_sha256,
        'study_sha256': args.study_sha256, **checked, 'primary_kernel_or_study_imported': False,
        'shared': 'Fraction, source admission, written period/curvature identities and older integer log/root primitives', 'physical_validation': False}
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.audit_sha256 and path.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', **checked, 'audit_sha256': record.sha(path)}))
