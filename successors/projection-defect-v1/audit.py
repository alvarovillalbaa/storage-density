"""Separate logarithmic roots, Taylor well depths and closed cosine integrals."""
import argparse
import json
import independent
import record


def evaluate(s, pin, study_sha, p):
    scale, reflection = record.parents()
    roles = []
    for j, job in enumerate(scale['jobs']):
        role = {'role_id': j, 'job_id': job['job_id'], 'source_kind': 'finite' if job['job_id'].startswith('finite:') else 'legacy',
            'w': job['w'], 'source_b_interval': job['b'], 'source_global_status': job['global_status'],
            'source_job_sha256': record.digest(job), **independent.bounds(job['w'], job['b'])}
        roles.append(role)
    limits = [r for r in scale['finite_roles'] if r['job_id'] is None]
    absent = [r for r in scale['legacy_roles'] if r['job_id'] is None]
    counts = record.counts(roles, limits, absent)
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_jobs_sha256': record.digest(scale['jobs']), 'source_finite_roles_sha256': record.digest(scale['finite_roles']),
        'source_legacy_roles_sha256': record.digest(scale['legacy_roles']), 'source_reflection_report_sha256': record.digest(reflection),
        'roles': roles, 'infinite_limits': limits, 'legacy_no_orbit_cards': absent, 'counts': counts, 'units': p['units'], 'limits': p['limits'],
        'sharp_projection_deficit_identity_proven': True, 'global_fundamental_energy_gap_bounded': True,
        'sharp_projection_deficit_value_numerically_computed': False, 'global_fundamental_failure_proven': False,
        'new_global_fundamental_certificate': False, 'old_global_labels_reclassified': False,
        'kinetic_stability_proven': False, 'physical_validation': False, 'native_or_consumer_admission': False,
        'new_measurements': 0, 'operating_authority': 'none'}
    if record.encoded(s) != record.encoded(expected):
        raise ValueError('complete independent projection-deficit report mismatch')
    if any(counts[k] != v for k, v in p['cohort'].items()):
        raise ValueError('secondary complete cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha,
        'counts': counts, 'source_period_jobs_rejoined': len(roles), 'effective_log_roots_rebuilt': 4,
        'cosine_closed_form_integrals_rebuilt': 8, 'report_dyadic_bits': 80,
        'old_period_quadrature_rerun': False, 'primary_kernel_or_study_imported': False,
        'shared': 'Source data,I/O,Fraction,96 bisection decisions,written variational proof and accepted integer log/root primitives',
        'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if record.sha(record.HERE/'results/study.json') != args.study_sha256:
        raise ValueError('external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    result = evaluate(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256, p)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact projection-defect audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
