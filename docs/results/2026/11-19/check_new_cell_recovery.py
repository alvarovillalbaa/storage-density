"""Additional complete-report metadata gates,corruption controls and FND wrappers."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import sys

from analyze_new_cell_recovery import OUT, OWNER, STAGE, BOUNDARY, boundary, science, REGISTRATION, FREEZE, SOURCE, STUDY, AUDIT


def need(value, reason):
    if not value: raise ValueError(reason)


def shape(report):
    expected = {**science.header(REGISTRATION), 'source_admission_sha256': SOURCE, 'status': 'PASS', 'local_new_cell_admitted': True,
        'new_fit_or_selection': False, 'physical_parameters_identified': False, 'physical_pack_thermal_lifetime_validated': False,
        'global_prior_exposure_known': False, 'operating_authority': 'none'}
    need(set(report) == set(expected)|{'cases', 'relative_transfer_target', 'cross_history_duplicate_groups'}, 'complete transfer report fields')
    for k, v in expected.items(): need(type(report[k]) is type(v) and report[k] == v, 'transfer metadata:'+k)
    need([c['cell_id'] for c in report['cases']] == ['B0045', 'B0046', 'B0047', 'B0048'], 'complete registered cells')
    for c in report['cases']:
        need(set(c) == {'cell_id', 'source', 'status', 'scores', 'relative_RC_RMSE_reduction', 'absolute_diagnostics'} and c['status'] == 'PASS', 'complete source case')
        need(c['relative_RC_RMSE_reduction'] is None or type(c['relative_RC_RMSE_reduction']) is str and Decimal(c['relative_RC_RMSE_reduction']).is_finite(), 'finite signed relative score')
        need(set(c['source']) == {'cell_id', 'records', 'invalid_records', 'operations', 'operation_counts', 'recorded_samples', 'discharges', 'ambient_temperatures_C', 'MAT_member_sha256'}, 'complete source metadata')
        for arm, scores in c['scores'].items():
            extra = {'scored_charge_domain_extrapolation_samples'} if arm.startswith('monotone') else set()
            need(set(scores) == {'rows', 'macro_MSE_V2', 'macro_RMSE_V', 'maximum_absolute_error_V', 'maximum_absolute_terminal_energy_relative_error'}|extra, 'complete score fields')
            for row in scores['rows']:
                additions = {'minimum_incremental_charge_Ah', 'maximum_incremental_charge_Ah', 'scored_charge_domain_extrapolation_samples'} if extra else set()
                keys = {'cell_id', 'operation_index', 'discharge_index', 'scored_samples', 'MSE_V2', 'RMSE_V', 'maximum_absolute_error_V', 'mean_error_V', 'source_sample_linear_energy_Wh', 'predicted_sample_linear_energy_Wh', 'terminal_energy_relative_error', 'prediction_sha256'}|additions
                need(set(row) == keys, 'complete record score fields')
    return True


def verify(report):
    shape(report); original_load = science.load
    def substituted(path): return report if Path(path) == STAGE/'results/study.json' else original_load(path)
    science.load = substituted
    try: return science.audit(REGISTRATION, SOURCE, STUDY)
    finally: science.load = original_load


def save(name, obj, check):
    if check: need((OUT/name).read_bytes() == science.encoded(obj), name)
    else: science.exclusive(OUT/name, obj)


def negative(check):
    boundary.install_adapter(FREEZE); report = science.load(STAGE/'results/study.json'); accepted = verify(report); checks = []
    need(accepted == science.load(STAGE/'results/independent.json'), 'complete report accepted against unchanged Decimal audit')
    def variant(name, change):
        forged = deepcopy(report); change(forged)
        try: verify(forged)
        except (ValueError, KeyError, TypeError) as exc: checks.append({'mutation': name, 'rejected': True, 'reason': type(exc).__name__+':'+str(exc)})
        else: raise AssertionError('forged transfer report accepted:'+name)
    variant('cell_removed', lambda r: r['cases'].pop())
    variant('source_boundary_forged', lambda r: r.__setitem__('source_boundary_freeze_sha256', '0'*64))
    variant('source_admission_forged', lambda r: r.__setitem__('source_admission_sha256', '0'*64))
    variant('fit_hidden', lambda r: r.__setitem__('new_fit_or_selection', True))
    variant('physical_fit_promoted', lambda r: r.__setitem__('physical_parameters_identified', True))
    variant('physical_validation_promoted', lambda r: r.__setitem__('physical_pack_thermal_lifetime_validated', True))
    variant('global_holdout_promoted', lambda r: r.__setitem__('global_prior_exposure_known', True))
    variant('operating_authority_promoted', lambda r: r.__setitem__('operating_authority', 'approved'))
    variant('score_field_omitted', lambda r: r['cases'][0]['scores']['monotone_rc'].pop('maximum_absolute_error_V'))
    variant('MAT_identity_forged', lambda r: r['cases'][0]['source'].__setitem__('MAT_member_sha256', '0'*64))
    variant('record_omitted', lambda r: r['cases'][0]['scores']['monotone_rc']['rows'].pop())
    variant('RMSE_changed', lambda r: r['cases'][0]['scores']['monotone_rc'].__setitem__('macro_RMSE_V', '0'))
    save('new-cell-recovery-negative-reports.json', {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'source_sha256': science.sha(Path(__file__)), 'accepted_report_matches_frozen_Decimal_audit': True,
        'scope': 'Additional complete metadata/shape gates plus the inherited Decimal80audit with in-memory forged-report substitution;no scientific file is modified. Shared decoder and written model remain explicit.'}, check)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check):
    boundary.checked(FREEZE); sys.path.insert(0, str(OWNER.parent/'research-contracts/src')); from research_contracts import validate, verify_payloads
    report = science.load(STAGE/'results/study.json'); envelopes = []; checks = []; artifacts = {}
    limitations = ['Released NASA source measurements,not new laboratory experiments or authenticated specimen/lot independence. Four new local cell labels share4C/1Aconditions that differ from exposed24C/pulsed fitting histories.',
        'Frozen four-model transfer fails its10%relative target and all48absolute voltage/energy diagnostics. Software/reference agreement is not physical prediction validity. No refit,discarded discharges or outcome-dependent cell substitution.',
        'The exact source document is README_45_46_47_48.txt. Original documentary-name refusal and compressed range remain;corrected source boundary is frozen before numeric decoding. Both compressed and inner-ZIP representations have distinct hash scopes.',
        'All288discharges exposed here. Exact time/voltage duplicates are checked against112prior histories and among new cells;distinct hashes do not authenticate independent lots or globally untouched data.',
        'Initial measured voltage is an allowed anchor. Subsequent measured voltage scores outputs only;Capacity,temperature,future duration or new fit do not enter prediction features. Separate Decimal80kernels share the MATdecoder and written model.',
        'NASA catalog requests donor/repository acknowledgment but does not settle redistribution licensing or sensor uncertainty. Local primary-source research copy only;no inferred license,endorsement,pack/thermal/lifetime validation,physical identification,hardware or operating authority.']
    items = [('registration', STAGE/'registration.json'), ('boundary', BOUNDARY/'freeze.json'), ('admission', STAGE/'source-admission.json'),
        ('compressed-source', boundary.TRANSPORT/'results/compressed-failed-body.bin'), ('raw-source', STAGE/'source/selected-package.zip'),
        ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/independent.json'), ('analysis', OUT/'new-cell-recovery-analysis.json')]
    for role, path in items:
        name = 'new-cell-recovery-'+role+'.artifact.json'; created = science.load(OUT/name)['provenance']['created_at'] if check else datetime.now(timezone.utc).isoformat()
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:new-cell:1.0.2:'+role, 'artifact_type': 'RegisteredCellTransfer'+role.title(), 'project_id': 'EN-02',
            'producer_version': 'sha256:'+FREEZE, 'evidence_class': 'measured' if role.endswith('source') else 'derived', 'payload_path': str(path.relative_to(OWNER)),
            'payload_sha256': science.sha(path), 'payload_schema': 'en02/new-cell-transfer/'+role+'/1.0.2',
            'units': {'time': 's', 'voltage': 'V', 'current': 'A', 'temperature': 'degC', 'energy': 'Wh'},
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': ['urn:sha256:'+p for p in (REGISTRATION, FREEZE, SOURCE, STUDY, AUDIT)],
                'parent_artifact_ids': [] if role == 'registration' else ['EN-02:new-cell:1.0.2:registration']}, 'limitations': limitations}
        need(not validate(obj, 'artifact', root=OWNER) and not verify_payloads(obj, root=OWNER), 'valid artifact:'+role)
        save(name, obj, check); artifacts[role] = obj; envelopes.append({'kind': 'artifact', 'role': role, 'path': name, 'sha256': science.sha(OUT/name)})
        for field, value in [('payload_sha256', '0'*64), ('payload_path', '../escape'), ('schema_version', '99')]:
            forged = deepcopy(obj); forged[field] = value; errors = validate(forged, 'artifact', root=OWNER)+verify_payloads(forged, root=OWNER)
            need(errors, 'artifact tamper refused'); checks.append({'role': role, 'mutation': field, 'rejected': True, 'errors': errors})
    for case in report['cases']:
        cell = case['cell_id']; name = 'new-cell-recovery-'+cell+'.dataset.json'; artifact = artifacts['raw-source']
        ids = [cell+':operation:'+str(r['operation_index']) for r in case['source']['records']]
        obj = {'schema_version': '0.1.0', 'dataset_id': 'EN-02:new-cell:1.0.2:'+cell, 'project_id': 'EN-02',
            'payload': {'artifact_id': artifact['artifact_id'], 'sha256': artifact['payload_sha256'], 'hash_scope': 'payload', 'locator': artifact['payload_path']},
            'source_url': science.load(STAGE/'protocol.json')['source_archive_URL'], 'source_version': 'NASA PCoE;'+cell+'.mat;member SHA256 '+case['source']['MAT_member_sha256'],
            'accessed_on': science.load(boundary.TRANSPORT/'results/compressed-terminal.json')['recorded_at'][:10], 'evidence_class': 'measured',
            'rights': {'status': 'unresolved', 'basis': 'NASA PCoE acknowledgment request;no explicit redistribution license established. Local primary-source research copy only.', 'allowed_uses': [], 'redistribution': 'requires_review'},
            'sensitivity': 'public_nonpersonal', 'row_count': len(ids), 'splits': [{'name': 'exposed-transfer', 'record_ids': ids}],
            'split_policy': {'grouping_key': 'whole source-labeled cell;manifest is the selected MATmember discharge view of the bound four-cell ZIP',
                'time_policy': 'Original discharge operation indices and samples retained;source date-vector timezone unknown;no random timestep split',
                'deduplication_policy': 'Exact original time/voltage fingerprints checked against112prior discharges and allnew cells;not lot authentication',
                'holdout_access_policy': 'Selected before local payload/numeric acquisition;allcells exposed after this evaluation;global prior exposure unknown'},
            'parent_dataset_ids': [], 'limitations': limitations}
        need(not validate(obj, 'dataset', root=OWNER) and not verify_payloads(obj, root=OWNER), 'valid dataset:'+cell)
        save(name, obj, check); envelopes.append({'kind': 'dataset', 'role': cell, 'path': name, 'sha256': science.sha(OUT/name)})
        for mutation in ('payload_hash', 'rights_enum', 'schema_version'):
            forged = deepcopy(obj)
            if mutation == 'payload_hash': forged['payload']['sha256'] = '0'*64
            elif mutation == 'rights_enum': forged['rights']['status'] = 'verified'
            else: forged['schema_version'] = '99'
            errors = validate(forged, 'dataset', root=OWNER)+verify_payloads(forged, root=OWNER); need(errors, 'dataset tamper refused')
            checks.append({'role': cell, 'mutation': mutation, 'rejected': True, 'errors': errors})
    save('new-cell-recovery-fnd.json', {'status': 'PASS', 'envelopes': envelopes, 'tamper_rejections': len(checks), 'checks': checks,
        'dataset_discharge_identifiers': 288, 'FND_source_changed': False, 'redistribution_rights_established': False, 'physical_validation': False}, check)
    print({'status': 'PASS', 'envelopes': len(envelopes), 'tamper_rejections': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('negative', 'contracts')); parser.add_argument('--check', action='store_true'); a = parser.parse_args()
    if a.mode == 'negative': negative(a.check)
    else: contracts(a.check)
