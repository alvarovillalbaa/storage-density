"""Separate report-domain readback; source decoder and sampling code not imported."""
import argparse
from copy import deepcopy
from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def verify(report, freeze):
    errors = []
    def require(value, message):
        if not value:
            errors.append(message)
    require(report['version'] == 'en02/gitt-step-preparation/1.0.0' and report['freeze_sha256'] == freeze, 'version/freeze')
    require(report['status'] == 'PREPARATION_VERIFIED_MEASURED_ANALYSIS_REFUSED', 'preparation only')
    require(report['complete_measured_records'] == report['new_physical_measurements'] == 0, 'no measured records')
    require(report['empirical_parameter_fit'] is False and report['native_or_consumer_admission'] is False, 'no fit/consumer')
    require(report['operating_authority'] == 'none' and report['laptop_recovery_data_inspected'] is False, 'no authority/recovery')
    context = report['source_context']
    require(context['DOI'] == '10.17632/98thdkgp8z.1' and context['notebook_code_executed'] is False
        and context['notebook_outputs_scientifically_reviewed'] is False
        and context['whole_archive_publisher_SHA256_verified'] is False, 'context boundary')
    intake = report['source_admission']
    require(intake['status'] == 'REFUSED_INCOMPLETE_ELECTRICAL_COHORT'
        and intake['complete_members'] == intake['source_numeric_rows_decoded'] == 0
        and intake['expected_members'] == 5, 'incomplete source refusal')
    require(intake['whole_archive_publisher_SHA256_verified'] is False
        and intake['source_code_executed'] is False and intake['physical_parameters_identified'] is False
        and intake['separate_thermal_members_acquired_or_used'] is False, 'source claims')
    minutes, counts = [4, 8, 10, 16, 32], [12480, 21603, 26135, 39805, 76297]
    require(len(intake['members']) == 5 and intake['complete_compressed_cohort_bytes_required'] == 4838334, 'cohort completeness')
    for m, n, item in zip(minutes, counts, intake['members']):
        require(item['member'] == f'I-V_cycler_tr_{m}mins.npy'
            and item['partial_NPY_header'] == {'descr': '|O', 'fortran_order': False, 'shape': [n]}
            and item['numeric_rows_decoded'] == 0 and item['status'] == 'REFUSED_MISSING_COMPLETE_MEMBER'
            and item['prefix_DEFLATE_end_reached'] is False, 'partial header only')
        require(not (HERE / f'source/nmc-iv-{m}-deflate').exists(), 'body remains absent')
        require(sha(HERE / f'source/nmc-iv-{m}-header') == item['source_header_sha256'], 'source header hash')
    require(report['source_body_DNS_failures_preserved'] == 5 and report['sandbox_escalation_rejections_preserved'] == 1, 'failure counts')
    require('all five complete electrical members required' in report['measured_analysis_refusal'], 'explicit no-analysis gate')
    example = report['authored_counterexample']
    require(example['status'] == 'PASS_AUTHORED_MODEL_IDENTITY' and example['physical_R0_identified'] is False
        and example['measured_data_used'] is False and example['independent_Decimal80_pair_comparisons'] == 8
        and example['all_recorded_current_voltage_pairs_identical_by_analytic_identity'] is True, 'authored example only')
    families = example['families']
    require(len(families) == 2 and [f['unobserved_switch_delay_s'] for f in families] == ['1', '10'], 'two authored families')
    numeric = 0
    with localcontext() as ctx:
        ctx.prec = 60
        for family in families:
            d = D(family['unobserved_switch_delay_s'])
            rp = (d / 100).exp() / 10
            r0 = D('0.2') - rp
            require(family['R0_ohm'] == format(r0, '.40f') and family['Rp_ohm'] == format(rp, '.40f'), 'RC coefficients')
            numeric += 2
            require(len(family['recorded_rest_voltage_V']) == len(family['recorded_apparent_recovery_ratios_ohm']) == 4, 'sample coverage')
            for t, v, q in zip([0, 1, 10, 60], family['recorded_rest_voltage_V'], family['recorded_apparent_recovery_ratios_ohm']):
                decay = (-D(t) / 100).exp() / 10
                require(v == format(4 - decay, '.40f') and q == format(D('0.2') - decay, '.40f'), 'observed curve/ratio')
                numeric += 2
    require(families[0]['R0_ohm'] != families[1]['R0_ohm'], 'distinct R0')
    require(families[0]['recorded_rest_voltage_V'] == families[1]['recorded_rest_voltage_V'], 'identical observed curve')
    return errors, numeric


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--report-sha256', required=True)
    parser.add_argument('--negative', action='store_true')
    args = parser.parse_args()
    if sha(HERE / 'freeze.json') != args.freeze_sha256 or sha(HERE / 'results/preparation.json') != args.report_sha256:
        raise ValueError('external pins differ')
    for name, digest in load(HERE / 'freeze.json')['files_sha256'].items():
        if sha(HERE / name) != digest:
            raise ValueError('freeze binding differs')
    report = load(HERE / 'results/preparation.json')
    errors, count = verify(report, args.freeze_sha256)
    if errors:
        raise ValueError(errors)
    refusals = []
    if args.negative:
        changes = [
            ('claim_measured_record', lambda r: r.update(complete_measured_records=1)),
            ('claim_empirical_fit', lambda r: r.update(empirical_parameter_fit=True)),
            ('claim_complete_cohort', lambda r: r['source_admission'].update(complete_members=5)),
            ('claim_decoded_rows', lambda r: r['source_admission'].update(source_numeric_rows_decoded=176320)),
            ('claim_archive_SHA', lambda r: r['source_admission'].update(whole_archive_publisher_SHA256_verified=True)),
            ('claim_code_execution', lambda r: r['source_context'].update(notebook_code_executed=True)),
            ('drop_member', lambda r: r['source_admission']['members'].pop()),
            ('drop_failure', lambda r: r.update(source_body_DNS_failures_preserved=4)),
            ('invent_R0', lambda r: r['authored_counterexample']['families'][0].update(R0_ohm='0.1')),
            ('invent_curve', lambda r: r['authored_counterexample']['families'][0]['recorded_rest_voltage_V'].__setitem__(0, '3.8')),
            ('grant_consumer_admission', lambda r: r.update(native_or_consumer_admission=True)),
            ('turn_synthetic_into_measurement', lambda r: r['authored_counterexample'].update(measured_data_used=True)),
        ]
        for name, mutate in changes:
            changed = deepcopy(report)
            mutate(changed)
            denied, _ = verify(changed, args.freeze_sha256)
            if not denied:
                raise ValueError('corruption accepted:' + name)
            refusals.append({'case': name, 'refused': True, 'errors': denied})
    print(json.dumps({'status': 'PASS', 'independent_Decimal60_values_read_back': count,
        'complete_report_corruptions_refused': len(refusals), 'refusals': refusals,
        'source_decoder_or_sampling_code_imported': False, 'independent_measurement_or_binary_format_validation': False}, sort_keys=True))


if __name__ == '__main__':
    main()
