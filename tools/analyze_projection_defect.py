"""Complete global-gap, sharp-deficit witness and retained-source tables."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/projection-defect-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record

FREEZE = 'd069b33a3faa571960e61709d6fa55beb2805e530007c50b5e1a40504d1e30d2'
STUDY = 'd66b6ab36fa4cf9a01b508422630ac1678bf2bbf0885d0f6215cc88d1e86351a'
AUDIT = 'a40a8a42dd89a1137e0d4ed133cbe2bf5b444355b508003c1f424536ca6a4007'


def decimal(x, upper, places=12):
    x = Q(x)*10**places
    n = x.numerator//x.denominator
    if upper and n < x:
        n += 1
    return str(n//10**places)+'.'+str(n%10**places).zfill(places)


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s, audit = [record.load(STAGE/n) for n in ['results/study.json', 'results/audit.json']]
    assert s['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['counts'] == s['counts']
    scale, reflection = record.parents()
    by = {r['job_id']: r for r in scale['finite_roles'] if r['job_id'] is not None}
    roles, witnesses, displays = [], [], []
    for r in s['roles']:
        flat = {k: r[k] for k in ['role_id', 'job_id', 'source_kind', 'w', 'source_global_status', 'source_job_sha256', 'status',
            'effective_interaction_for_uniform_upper', 'quartic_projection_deficit_upper',
            'even_component_L2_squared_upper_for_global_minimizer', 'cosine_squared_amplitude',
            'scaled_minimum_identified_by_parent', 'scaled_minimum_class', 'global_fundamental_failure_proven', 'new_global_fundamental_certificate']}
        for key in ['source_b_interval', 'effective_excess_interval', 'effective_binodal_amplitude_interval', 'effective_bulk_depth_interval',
                'projection_deficit_interval', 'fundamental_global_energy_gap_interval', 'cosine_energy_minus_uniform_interval', 'scaled_stiffness_interval']:
            flat[key+'_lower'], flat[key+'_upper'] = r[key]
        roles.append(flat)
        if r['status'] == 'POSITIVE_PROJECTION_DEFICIT_GLOBAL_GAP_BOUNDED':
            old = by[r['job_id']]
            witnesses.append({**flat, 'source_q': old['q'], 'source_rho': old['rho']})
            displays.append({'job_id': r['job_id'], 'w': r['w'], 'q': old['q'], 'rho': old['rho'],
                'b_range_out12': [decimal(r['source_b_interval'][0], False), decimal(r['source_b_interval'][1], True)],
                'projection_deficit_range_out12': [decimal(r['projection_deficit_interval'][0], False), decimal(r['projection_deficit_interval'][1], True)],
                'global_gap_range_out12': ['0', decimal(r['fundamental_global_energy_gap_interval'][1], True)],
                'even_L2_squared_upper_out12': decimal(r['even_component_L2_squared_upper_for_global_minimizer'], True),
                'effective_bulk_upper_tightens_quartic': Q(r['projection_deficit_interval'][1]) < Q(r['quartic_projection_deficit_upper'])})
    limits = [{k: r[k] for k in ['role_id', 'w', 'q', 'rho', 'status', 'finite_positive_b_profile_claimed', 'b_limit', 'epsilon_limit', 'unit_domain_width_limit']}
        | {'left_quantile_position_limit': r['quantile_position_limits'][0], 'right_quantile_position_limit': r['quantile_position_limits'][1]} for r in s['infinite_limits']]
    absent = s['legacy_no_orbit_cards']
    tables = {'projection-defect-roles.csv': roles, 'projection-defect-witnesses.csv': witnesses,
        'projection-defect-limits.csv': limits, 'projection-defect-absences.csv': absent}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    lineage = {'status': 'PASS', 'parent_pins': record.PINS, 'source_binding_sha256': record.sha(STAGE/'source-binding.json'),
        'source_binding_files': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'source_jobs_sha256': s['source_jobs_sha256'], 'source_finite_roles_sha256': s['source_finite_roles_sha256'],
        'source_legacy_roles_sha256': s['source_legacy_roles_sha256'], 'source_reflection_report_sha256': s['source_reflection_report_sha256'],
        'source_period_quadrature_rerun': False, 'old_global_labels_reclassified': False,
        'physical_validation': False, 'native_or_consumer_admission': False}
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': s['counts'], 'below_gate_profiles': displays,
        'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[n]),
            'cells': sum(len(r) for r in tables[n])} for n, raw in payloads.items()},
        'sharp_projection_deficit_identity_proven': True, 'sharp_projection_deficit_value_numerically_computed': False,
        'global_fundamental_failure_proven': False, 'new_global_fundamental_certificate': False,
        'kinetic_stability_proven': False, 'physical_validation': False, 'native_or_consumer_admission': False, 'limits': p['limits']}
    return result, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, payloads, lineage = analyze()
    payloads.update({'projection-defect-analysis.json': record.encoded(result), 'projection-defect-lineage.json': record.encoded(lineage)})
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({k: result[k] for k in ['status', 'counts', 'below_gate_profiles', 'CSV']}).decode(), end='')
