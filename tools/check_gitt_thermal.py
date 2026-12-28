"""Complete report corruption refusals and local FND byte interchange."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-thermal-intake-v1.0.1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit
import record
from analyze_gitt_thermal import pins, analyze

UNITS = {'time': 's (source declared)', 'sensor_top': 'V (source declared)',
         'sensor_bottom': 'V (source declared)', 'current': 'A (source declared)',
         'electrical_voltage': 'V (source declared)'}


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, KeyError, TypeError, IndexError, StopIteration) as exc:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'GITT_raw_thermal_intake_refused', 'message': str(exc)}]}
    raise AssertionError('forgery admitted: '+label)


def negative(check=False):
    scientific = pins()
    p = record.checked(scientific['freeze.json'])
    d = record.load(STAGE/'results/study.json')
    wanted = audit.expected(p, scientific['freeze.json'])
    positive = audit.verify(d, wanted)
    mutations = [
        ('status-promotion', lambda x: x.update(status='QUALIFIED')),
        ('wrong-version', lambda x: x.update(version='main')),
        ('wrong-freeze', lambda x: x.update(freeze_sha256='0'*64)),
        ('wrong-publisher-digest', lambda x: x.update(whole_archive_sha256='0'*64)),
        ('partial-archive-as-complete', lambda x: x.update(whole_archive_bytes=100)),
        ('missing-thermal-file', lambda x: x['traces'].pop()),
        ('missing-source-rows', lambda x: x['counts'].update(thermal_rows=1)),
        ('calibrated-heat-promotion', lambda x: x.update(calibrated_heat_flow_or_temperature=True)),
        ('synchronized-clock-promotion', lambda x: x.update(physical_clock_synchronization=True)),
        ('physical-validation-promotion', lambda x: x.update(physical_validation=True)),
        ('native-admission-promotion', lambda x: x.update(native_admission=True)),
        ('new-measurement-promotion', lambda x: x.update(new_measurements=1)),
        ('missing-limit', lambda x: x['limits'].pop()),
        ('temperature-unit-forgery', lambda x: x['units']['thermal'].__setitem__(1, 'degrees C')),
        ('thermal-row-count-forgery', lambda x: x['traces'][0]['thermal'].update(rows=1)),
        ('thermal-clock-forgery', lambda x: x['traces'][0]['thermal'].update(time_last_s='0')),
        ('thermal-channel-range-forgery', lambda x: x['traces'][0]['thermal']['channels']['sensor_top_V'].update(range=['0', '0'])),
        ('thermal-cadence-forgery', lambda x: x['traces'][0]['thermal'].update(positive_cadence_range_s=['1', '1'])),
        ('thermal-row-digest-forgery', lambda x: x['traces'][0].update(thermal_hex_rows_sha256='0'*64)),
        ('literal-zero-equals-sync', lambda x: x['traces'][0]['literal_pair'].update(common_physical_clock_established=True)),
        ('literal-overlap-forgery', lambda x: x['traces'][-1]['literal_pair'].update(electrical_rows_inside_closed_thermal_span=76297)),
        ('literal-match-forgery', lambda x: x['traces'][0]['literal_pair'].update(unique_shared_timestamps=2)),
        ('old-electrical-cell-forgery', lambda x: x.update(old_electrical_numeric_cells_equal=0)),
        ('thermal-table-digest-forgery', lambda x: x['thermal_table'].update(canonical_sha256='0'*64)),
    ]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        checks.append(refused(label, lambda: audit.verify(fake, wanted)))
    result = {'status': 'PASS', 'complete_positive_audit': positive, 'complete_report_refusals': len(checks),
              'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'scientific_pins': scientific,
              'expected_matrix_recomputed_before_mutations': True, 'physical_validation': False}
    target = OUT/'gitt-thermal-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print(record.encoded({'status': 'PASS', 'complete_report_refusals': len(checks)}).decode(), end='')


def graph(lineage):
    assert lineage == analyze()[2]
    for key in ['original_freeze', 'original_refusal', 'publisher_object', 'publisher_receipt', 'old_electrical_tape', 'thermal_tape']:
        value = lineage[key]
        rel = Path(value['path'])
        target = OWNER/rel
        assert not rel.is_absolute() and '..' not in rel.parts and not target.is_symlink()
        assert target.resolve().is_relative_to(OWNER) and record.sha(target) == value['sha256']
    return {'transitive_payloads_reopened': 6, 'scientific_source_regenerated': False}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    scientific = pins()
    target = OUT/'gitt-thermal-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    lineage = record.load(OUT/'gitt-thermal-lineage.json')
    reopened = graph(lineage)
    prefix = 'successors/gitt-thermal-intake-v1.0.1/'
    payloads = [('freeze', prefix+'freeze.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('thermal-tape', prefix+'results/thermal-rows.csv.gz'),
                ('analysis', 'docs/results/2026/11-21/gitt-thermal-analysis.json'),
                ('lineage', 'docs/results/2026/11-21/gitt-thermal-lineage.json')]

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'GITT_source_declared_units_refused', 'path': 'units'})
        return found

    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:gitt-thermal:1.0.1:'+label,
               'project_id': 'EN-02', 'artifact_type': 'RawVoltageClockIntake',
               'producer_version': 'sha256:'+scientific['freeze.json'], 'payload_schema': 'en02/gitt-thermal/'+label+'/1.0.1',
               'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload), 'units': UNITS,
               'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+scientific['freeze.json'],
                              'source_refs': ['https://doi.org/10.17632/98thdkgp8z.1', 'urn:sha256:'+lineage['publisher_object']['sha256']], 'parent_artifact_ids': []},
               'limitations': ['Raw sensor voltages only;source-declared units,not calibrated heat flow,temperature,entropy,energy,uncertainty or physical parameters.',
                               'One source candidate with five protocol labels;not five authenticated independent specimens or a held-out confirmation.',
                               'Literal timestamp overlap and exact equality assume common origin for comparison only;no physical synchronization,offset correction or actuator timing.',
                               'Source attribution:Thenaisie,Ahmad,Lee(2022),MendeleyDataV1,DOI10.17632/98thdkgp8z.1;publisher declaresCCBY4.0.No independent rights review or publication.',
                               'Shared bounded binary decoder;independent lexical exact-rational clock/statistical audit. Original memo-budget refusal and DNS failures retained.',
                               'FND validates bytes/structure,not scientific truth. No native/consumer admission,physical validation,installation,hardware authority or recovered-laptop merge.']}
        assert not errors(obj), errors(obj)
        path = OUT/('gitt-thermal-'+label+'.artifact.json')
        if check:
            assert path.read_bytes() == record.encoded(obj)
        else:
            record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['sensor_top'] = 'W'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for key in ['publisher_object', 'thermal_tape', 'old_electrical_tape']:
        fake = copy.deepcopy(lineage)
        fake[key]['sha256'] = '0'*64
        graph_checks.append(refused(key+'-forgery', lambda: graph(fake)))
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
              'structured_tamper_refusals': len(checks), 'transitive_source_graph': reopened,
              'graph_checks': graph_checks, 'transitive_refusals': len(graph_checks),
              'FND_source_changed': False, 'physical_validation': False}
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
