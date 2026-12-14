"""Complete finite spatial scales, inherited source roles and exact cell tables."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
import gzip
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/finite-scale-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record
import audit


def pins():
    p = record.load(OUT/'finite-scale-pins.json')
    assert set(p) == {'freeze.json', 'results/study.json', 'results/audit.json'}
    assert p['freeze.json'] == 'd90674d1bbc4949a66ba40270582a9c13328e63738d194feb89108cf9e27ea0c'
    for name, value in p.items():
        assert len(value) == 64 and record.sha(STAGE/name) == value
    first = record.load(OUT/'finite-scale-first.json')
    assert first['status'] == 'PASS' and len(first['checks']) == 2
    assert all(x['returncode'] == 0 for x in first['checks'])
    study, proof = [record.decode(x['stdout'].splitlines()[-1]) for x in first['checks']]
    assert study['study_sha256'] == p['results/study.json'] and proof['audit_sha256'] == p['results/audit.json']
    record.checked(p['freeze.json'])
    return p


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
    scientific = pins()
    s, proof = [record.load(STAGE/'results'/name) for name in ['study.json', 'audit.json']]
    assert s['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == scientific['results/study.json']
    assert s['counts'] == proof['counts'] and proof['primary_kernel_or_study_imported'] is False and proof['primary_adaptive_search_rerun'] is False
    tape = record.read_tape(s['tape'])
    parent, branch, reflection, states = record.source()
    job_by = {x['job_id']: x for x in s['jobs']}
    assert len(job_by) == len(tape['jobs']) == 67
    periods, coordinates, legacy, covers = [], [], [], []
    max_J = max_b = max_width = Q(0)
    for job in s['jobs']:
        J, b = tuple(map(Q, job['J'])), tuple(map(Q, job['b']))
        max_J, max_b = max(max_J, (J[1]-J[0])/J[0]), max(max_b, (b[1]-b[0])/b[0])
        periods.append({'job_id': job['job_id'], 'w': job['w'], 'delta_lower': job['delta'][0], 'delta_upper': job['delta'][1],
            'J_lower': job['J'][0], 'J_upper': job['J'][1], 'travel_lower': job['travel_integral'][0], 'travel_upper': job['travel_integral'][1],
            'reflected_cycle_over_epsilon_lower': job['reflected_cycle_over_epsilon'][0], 'reflected_cycle_over_epsilon_upper': job['reflected_cycle_over_epsilon'][1],
            'epsilon_lower': job['epsilon'][0], 'epsilon_upper': job['epsilon'][1], 'b_lower': job['b'][0], 'b_upper': job['b'][1],
            'reflection_gate': job['reflection_gate'], 'global_status': job['global_status'], 'leaves': job['leaves'], 'source_sha256': job['source_sha256']})
    for role in s['finite_roles']:
        finite = role['job_id'] is not None
        w = role['unit_domain_width'] if finite else ['0', '0']
        l = role['left_quantile_position'] if finite else ['1/2', '1/2']
        r = role['right_quantile_position'] if finite else ['1/2', '1/2']
        if finite:
            a, b = map(Q, w)
            max_width = max(max_width, (b-a)/a)
        coordinates.append({'role_id': role['role_id'], 'w': role['w'], 'q': role['q'], 'rho': role['rho'], 'status': role['status'],
            'job_id': role['job_id'], 'unit_domain_width_lower': w[0], 'unit_domain_width_upper': w[1],
            'left_position_lower': l[0], 'left_position_upper': l[1], 'right_position_lower': r[0], 'right_position_upper': r[1],
            'global_status': job_by[role['job_id']]['global_status'] if finite else 'NOT_A_FINITE_POSITIVE_B_PROFILE', 'physical_length_identified': False})
    for role in s['legacy_roles']:
        legacy.append({'card_id': role['card_id'], 'status': role['status'], 'source_status': role['source_status'], 'job_id': role['job_id'],
            'source_sha256': role['source_sha256'], 'J_overlap': role.get('J_overlap'), 'b_overlap': role.get('b_overlap'),
            'new_J_strictly_narrower': role.get('new_J_strictly_narrower'), 'old_classification_rewritten': False})
    for job in tape['jobs']:
        for left, right, low, high in job['leaves']:
            covers.append({'job_id': job['job_id'], 'left': left, 'right': right, 'integral_lower': low, 'integral_upper': high})
    payloads, csv_meta = {}, {}
    for name, rows in [('periods', periods), ('coordinates', coordinates), ('legacy', legacy), ('covers', covers)]:
        raw = csv_bytes(rows)
        compressed = name == 'covers'
        filename = 'finite-scale-'+name+'.csv'+('.gz' if compressed else '')
        body = gzip.compress(raw, mtime=0) if compressed else raw
        payloads[filename] = body
        csv_meta[filename] = {'sha256': hashlib.sha256(body).hexdigest(), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
            'canonical_bytes': len(raw), 'rows': len(rows), 'cells': sum(len(x) for x in rows)}
    chains = defaultdict(list)
    for role in s['finite_roles']:
        if role['job_id'] is not None:
            chains[role['w'], role['q']].append(role)
    chain_proofs = []
    for (w, q), rows in sorted(chains.items()):
        ordered = sorted(rows, key=lambda x: Q(x['rho']))
        assert len(ordered) == 4
        for left, right in zip(ordered, ordered[1:]):
            lj, rj = job_by[left['job_id']], job_by[right['job_id']]
            assert Q(lj['b'][1]) < Q(rj['b'][0])
            assert Q(left['unit_domain_width'][1]) < Q(right['unit_domain_width'][0])
        chain_proofs.append({'w': w, 'q': q, 'roles': 4, 'stiffness_strictly_increases': True, 'unit_width_strictly_increases': True})
    group_rows = []
    for w in sorted({x['w'] for x in s['finite_roles']}, key=Q):
        rows = [x for x in s['finite_roles'] if x['w'] == w and x['job_id'] is not None]
        bs = [tuple(map(Q, job_by[x['job_id']]['b'])) for x in rows]
        ws = [tuple(map(Q, x['unit_domain_width'])) for x in rows]
        group_rows.append({'w': w, 'finite_profiles': len(rows), 'b_range_display': display((min(x[0] for x in bs), max(x[1] for x in bs))),
            'unit_width_range_display': display((min(x[0] for x in ws), max(x[1] for x in ws))),
            'global_statuses': dict(Counter(job_by[x['job_id']]['global_status'] for x in rows))})
    bindings = {'parent_'+name: {'path': str((record.PARENT/name).relative_to(OWNER)), 'sha256': value} for name, value in record.PINS.items()}
    for key, path in [('period_tape', STAGE/s['tape']['path']), ('legacy_study', OWNER/'successors/stationary-branch-v1/results/study.json'),
        ('legacy_audit', OWNER/'successors/stationary-branch-v1/results/audit.json'), ('reflection_study', OWNER/'successors/reflection-minimum-v1/results/study.json'),
        ('reflection_audit', OWNER/'successors/reflection-minimum-v1/results/audit.json')]:
        bindings[key] = {'path': str(path.relative_to(OWNER)), 'sha256': record.sha(path)}
    lineage = {'version': record.VERSION, 'scientific_pins': scientific, 'bindings': bindings,
        'source_views_sha256': record.digest(states['views']), 'source_states_sha256': record.digest(states['source_states']),
        'legacy_cards_sha256': record.digest(branch['cards']), 'source_reflection_sha256': record.digest(reflection),
        'new_measurements': 0, 'physical_validation': False}
    cohort = {'inherited_parent_table_roles': len(s['finite_roles']), 'positive_finite_source_profiles': sum(x['job_id'] is not None for x in s['finite_roles']),
        'infinite_source_limits': sum(x['job_id'] is None for x in s['finite_roles']), 'legacy_cards': len(s['legacy_roles']),
        'legacy_finite_period_controls': sum(x['job_id'] is not None for x in s['legacy_roles']), 'legacy_no_orbit_controls': sum(x['job_id'] is None for x in s['legacy_roles'])}
    summary = {'status': 'PASS', 'scientific_pins': scientific, 'source_study_counts': s['counts'], 'cohort': cohort,
        'counter_semantics': 'The raw study count finite_source_roles is the full 60-row finite-wall parent table including 12 limits; protocol finite_source_roles is the 48 positive finite profiles. Explicit cohort fields above disambiguate both without rewriting either frozen record.',
        'groups': group_rows, 'strict_depth_chains': chain_proofs, 'interval_containments': proof['interval_containments'],
        'maximum_relative_J_width': str(max_J), 'maximum_relative_b_width': str(max_b), 'maximum_relative_unit_width': str(max_width),
        'maximum_relative_width_display': {'J': display((max_J, max_J)), 'b': display((max_b, max_b)), 'unit_domain_width': display((max_width, max_width))},
        'CSV': csv_meta, 'lineage_sha256': record.digest(lineage), 'physical_length_identified': False, 'physical_validation': False}
    return summary, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, payloads, lineage = analyze()
    for name, value in [('finite-scale-analysis.json', summary), ('finite-scale-lineage.json', lineage)]:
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
    print(record.encoded({'status': 'PASS', 'cohort': summary['cohort'], 'source_study_counts': summary['source_study_counts'],
        'groups': summary['groups'], 'CSV_rows': sum(x['rows'] for x in summary['CSV'].values()), 'CSV_cells': sum(x['cells'] for x in summary['CSV'].values())}).decode(), end='')
