"""Every finite-interface width, endpoint, old applicability role and provenance."""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/finite-wall-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record
import audit

PINS = {'freeze.json': '916f5d8b46117be7d9778e3a604d0fc341c70683c62d3d28395d2de7c08781f7',
        'results/study.json': '149387e2a598acc47e4c9eae4f08c82f6a7ac79514aabb5d5584fe9af9941441',
        'results/audit.json': '955cbea27e9fa9b4e5403a92346e9dc7737e23248a4cc7cdff8640e2373c0ce6'}


def pins():
    for name, pin in PINS.items():
        assert record.sha(STAGE/name) == pin
    record.checked(PINS['freeze.json'])
    return PINS


def display(pair):
    answer = []
    for v, mode in zip(pair, [ROUND_FLOOR, ROUND_CEILING], strict=True):
        with localcontext() as context:
            context.prec, context.rounding = 7, mode
            answer.append(format(D(v.numerator)/D(v.denominator), '.6e'))
    return answer


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    pins()
    r, proof = [record.load(STAGE/'results'/name) for name in ['study.json', 'audit.json']]
    assert r['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == PINS['results/study.json']
    assert proof['counts'] == r['counts'] and proof['endpoint_brackets_checked'] == 48
    assert proof['primary_search_rerun'] is False and proof['primary_kernel_or_study_imported'] is False
    widths, endpoints, joins, refinements = [], [], [], []
    relative_widths = []
    for role in r['roles']:
        w = list(map(Q, role['width_over_epsilon']))
        ratio = list(map(Q, role['finite_to_wall_width_ratio']))
        relative = (w[1]-w[0])/w[0]
        relative_widths.append(relative)
        widths.append({'role_id': role['role_id'], 'w': role['w'], 'q': role['q'], 'rho': role['rho'], 'status': role['status'],
            'depth_lower': role['endpoint_depth'][0], 'depth_upper': role['endpoint_depth'][1],
            'width_over_epsilon_lower': str(w[0]), 'width_over_epsilon_upper': str(w[1]),
            'finite_to_wall_ratio_lower': str(ratio[0]), 'finite_to_wall_ratio_upper': str(ratio[1]),
            'universal_ratio_upper': role['universal_ratio_upper'][1], 'numeric_strict_inflation': role['numeric_strict_inflation'],
            'relative_enclosure_width': str(relative), 'quadrature_cells': role['quadrature_cells']})
        ep = role['endpoint']
        if ep is not None:
            a, b = map(Q, ep['lower_composition'])
            assert 0 < a < b < Q(1, 2) and b-a <= Q(1, 10**12)
            endpoints.append({'role_id': role['role_id'], 'w': role['w'], 'q': role['q'], 'rho': role['rho'],
                'lower_turning_composition_lower': str(a), 'lower_turning_composition_upper': str(b),
                'amplitude_lower': ep['amplitude_interval'][0], 'amplitude_upper': ep['amplitude_interval'][1],
                'left_residual_lower': ep['left_residual'][0], 'left_residual_upper': ep['left_residual'][1],
                'right_residual_lower': ep['right_residual'][0], 'right_residual_upper': ep['right_residual'][1],
                'bisections': ep['bisection_iterations'], 'numeric_period_or_stiffness_computed': False})
    for role in r['old_quantile_roles']:
        rho = role['depth_to_quantile_ratio']
        bound = role.get('finite_to_wall_ratio_universal_upper')
        joins.append({'card_id': role['card_id'], 'w': role['w'], 'delta': role['delta'], 'q': role['q'], 'status': role['status'],
            'source_status': role['source_status'], 'depth_to_quantile_ratio_lower': None if rho is None else rho[0],
            'depth_to_quantile_ratio_upper': None if rho is None else rho[1], 'universal_ratio_upper': None if bound is None else bound[1],
            'old_card_sha256': role['old_card_sha256'], 'old_classification_rewritten': False})
    for ref in r['refinements']:
        refinements.append({'w': ref['w'], 'source_a_lower': ref['source_a'][0], 'source_a_upper': ref['source_a'][1],
            'refined_a_lower': ref['refined_a'][0], 'refined_a_upper': ref['refined_a'][1],
            'minimum_lower': ref['minimum'][0], 'minimum_upper': ref['minimum'][1], 'iterations': ref['iterations']})
    payloads, csv_meta = {}, {}
    for name, rows in [('widths', widths), ('endpoints', endpoints), ('old-quantiles', joins), ('refinements', refinements)]:
        filename = 'finite-wall-'+name+'.csv'
        raw = csv_bytes(rows)
        payloads[filename] = raw
        csv_meta[filename] = {'sha256': hashlib.sha256(raw).hexdigest(), 'rows': len(rows), 'cells': sum(len(x) for x in rows)}
    groups = []
    for rho in ['0', '1/100', '1/10', '1/2', '9/10']:
        rows = [x for x in r['roles'] if x['rho'] == rho]
        a = [Q(x['finite_to_wall_width_ratio'][0]) for x in rows]
        b = [Q(x['finite_to_wall_width_ratio'][1]) for x in rows]
        groups.append({'rho': rho, 'roles': len(rows), 'minimum_ratio_enclosure': [str(min(a)), str(min(b))],
            'maximum_ratio_enclosure': [str(max(a)), str(max(b))],
            'minimum_ratio_display': display((min(a), min(b))), 'maximum_ratio_display': display((max(a), max(b)))})
    lineage_paths = {name: OWNER/name for name in record.PINS}
    surface = record.OWNER/'successors/surface-energy-v1'
    old_surface = record.load(surface/'results/study.json')
    for i, profile in enumerate(old_surface['profiles']):
        lineage_paths['source_integrand_'+str(i)] = surface/profile['integrand_binding']['path']
    for name in ['successors/stationary-branch-v1/results/study.json', 'successors/stationary-branch-v1/results/audit.json',
                 'successors/regular-solution-v1/results/study.json']:
        lineage_paths[name] = OWNER/name
    lineage = {'version': record.VERSION, 'scientific_pins': PINS,
        'bindings': {k: {'path': str(v.relative_to(OWNER)), 'sha256': record.sha(v)} for k, v in lineage_paths.items()},
        'source_nodes_reused': 8196, 'source_views_sha256': r['source_views_sha256'], 'source_states_sha256': r['source_states_sha256'],
        'old_stationary_cards_sha256': r['old_stationary_cards_sha256'], 'new_measurements': 0, 'physical_validation': False}
    summary = {'status': 'PASS', 'scientific_pins': PINS, 'counts': r['counts'], 'groups': groups,
        'maximum_width_relative_enclosure': str(max(relative_widths)), 'maximum_width_relative_enclosure_display': display((max(relative_widths), max(relative_widths))),
        'interval_containments': proof['interval_containments'], 'CSV': csv_meta, 'lineage_sha256': record.digest(lineage),
        'continuous_sufficient_relative_error_gates': [{'maximum_relative_width_excess': str(e), 'rho_ceiling': str(1-(1+e)**-2)}
            for e in [Q(1, 100), Q(1, 10), Q(1)]], 'physical_width_identified': False, 'physical_validation': False}
    return summary, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, payloads, lineage = analyze()
    for name, value in [('finite-wall-analysis.json', summary), ('finite-wall-lineage.json', lineage)]:
        if args.check:
            assert (OUT/name).read_bytes() == record.encoded(value)
        else:
            record.write(OUT/name, value)
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({'status': 'PASS', 'counts': summary['counts'], 'groups': summary['groups'],
        'CSV_rows': sum(x['rows'] for x in summary['CSV'].values()), 'CSV_cells': sum(x['cells'] for x in summary['CSV'].values()),
        'maximum_width_relative_enclosure_display': summary['maximum_width_relative_enclosure_display']}).decode(), end='')
