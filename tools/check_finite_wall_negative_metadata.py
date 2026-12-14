"""Versioned semantic correction of a raw fail-fast refusal receipt's metadata."""
import argparse
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/finite-wall-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record


def corrected():
    old_path = OUT/'finite-wall-negative.json'
    old = record.load(old_path)
    checker = OWNER/'tools/check_finite_wall.py'
    assert old['status'] == 'PASS' and old['whole_record_refusals'] == len(old['checks']) == 32
    assert old['checker_sha256'] == record.sha(checker)
    assert old['positive_complete_domain_audit_recomputed'] is True
    assert old['source_and_verified_numeric_node_cache_reused'] is True
    assert old['all_quadrature_and_endpoint_checks_recomputed_per_mutation'] is True
    assert all(x['rejected'] and x['structured_errors'] for x in old['checks'])
    source = checker.read_text()
    assert "audit.evaluate(fake, scientific['freeze.json'], sources, cache)" in source
    assert "refused(label, lambda:" in source
    assert 'assert len(report[\'roles\']) == 60' in (STAGE/'audit.py').read_text()
    value = {k: v for k, v in old.items() if k != 'all_quadrature_and_endpoint_checks_recomputed_per_mutation'}
    value.update({'metadata_version': 'en02/finite-wall-negative-metadata/1.0.1',
        'raw_receipt': {'path': old_path.name, 'sha256': record.sha(old_path)},
        'correction_script_sha256': record.sha(Path(__file__)),
        'corrected_field': 'all_quadrature_and_endpoint_checks_recomputed_per_mutation',
        'full_certificate_auditor_invoked_for_each_mutation': True,
        'checks_short_circuit_on_established_refusal': True,
        'all_quadrature_and_endpoint_checks_recomputed_per_mutation': False,
        'source_and_verified_numeric_node_cache_reused': True,
        'new_scientific_execution': False, 'scientific_outcomes_changed': False,
        'reason': 'The complete auditor is called for each mutation, but early shape/root refusals short-circuit before all quadrature or endpoint checks. The original 32 refusals and executed-checker identity are retained.'})
    assert value['checks'] == old['checks'] and value['scientific_pins'] == old['scientific_pins']
    return value


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    value = corrected()
    target = OUT/'finite-wall-negative-v1.0.1.json'
    if args.check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'metadata_version': value['metadata_version'], 'unchanged_scientific_refusals': 32,
        'raw_receipt_sha256': value['raw_receipt']['sha256']}).decode(), end='')
