"""Uniform global-energy and reflection-deficit bounds on all accepted b boxes."""
import argparse
import json
import kernel
import record


def run(pin, p):
    scale, reflection = record.parents()
    roles = []
    for job in scale['jobs']:
        roles.append({'role_id': len(roles), 'job_id': job['job_id'], 'source_kind': 'finite' if job['job_id'].startswith('finite:') else 'legacy',
            'w': job['w'], 'source_b_interval': job['b'], 'source_global_status': job['global_status'],
            'source_job_sha256': record.digest(job), **kernel.bounds(job['w'], job['b'])})
    limits = [r for r in scale['finite_roles'] if r['job_id'] is None]
    absent = [r for r in scale['legacy_roles'] if r['job_id'] is None]
    counts = record.counts(roles, limits, absent)
    if any(counts[k] != v for k, v in p['cohort'].items()):
        raise ValueError('complete registered source roles')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_jobs_sha256': record.digest(scale['jobs']), 'source_finite_roles_sha256': record.digest(scale['finite_roles']),
        'source_legacy_roles_sha256': record.digest(scale['legacy_roles']), 'source_reflection_report_sha256': record.digest(reflection),
        'roles': roles, 'infinite_limits': limits, 'legacy_no_orbit_cards': absent, 'counts': counts, 'units': p['units'], 'limits': p['limits'],
        'sharp_projection_deficit_identity_proven': True, 'global_fundamental_energy_gap_bounded': True,
        'sharp_projection_deficit_value_numerically_computed': False, 'global_fundamental_failure_proven': False,
        'new_global_fundamental_certificate': False, 'old_global_labels_reclassified': False,
        'kinetic_stability_proven': False, 'physical_validation': False, 'native_or_consumer_admission': False,
        'new_measurements': 0, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact projection-defect replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
