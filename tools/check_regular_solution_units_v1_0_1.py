"""Versioned dimensionless unit declarations; preserve original envelopes."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/regular-solution-v1'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
from research_contracts import validate, verify_payloads
FREEZE = '4d1e811df13be49d56d9dd68d63f1920b6a12dc69ab93d941e5cbd644bb5299f'
UNITS = {key: '1' for key in ['composition', 'interaction', 'free_energy', 'potential', 'reduced_voltage', 'shape_work']}


def errors(obj):
    found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
    if obj.get('units') != UNITS: found.append({'code': 'reduced_quantity_unit_mismatch', 'message': 'All retained values are normalized dimensionless quantities,not their dimensional normalization scales.'})
    return found


def main(check=False):
    record.checked(FREEZE); original = record.load(OUT/'regular-solution-fnd.json')
    path = OUT/'regular-solution-normalized-units-v1.0.1.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    envelopes = []; checks = []
    for prior in original['envelopes']:
        old_path = OUT/prior['path']; old = record.load(old_path)
        assert record.sha(old_path) == prior['sha256'] and old['producer_version'] == 'sha256:'+FREEZE
        assert old['units']['free_energy'] == 'RT_per_mol_sites' and old['units']['shape_work'] == 'NRT'
        obj = copy.deepcopy(old); label = old['artifact_id'].rsplit(':', 1)[1]
        obj['artifact_id'] = 'EN-02:regular-solution:1.0.1:normalized-units:'+label; obj['units'] = UNITS
        obj['provenance'].update(created_at=created, parent_artifact_ids=[old['artifact_id']])
        obj['provenance']['source_refs'].append('urn:sha256:'+prior['sha256'])
        obj['limitations'].append('Unit-declaration correction only: f=G/(NRT),mu/(RT),F(V-Vref)/(RT)andshapeW/(NRT)are dimensionless. Original scale-label declarations remain historical;scientific payloads and freezes are unchanged.')
        assert not errors(obj), errors(obj)
        output = OUT/('regular-solution-'+label+'-normalized-units-v1.0.1.artifact.json')
        if check: assert output.read_bytes() == record.encoded(obj)
        else: record.write(output, obj)
        assert obj['payload_path'] == old['payload_path'] and obj['payload_sha256'] == old['payload_sha256']
        envelopes.append({'path': output.name, 'sha256': record.sha(output), 'original_path': old_path.name, 'original_sha256': prior['sha256']})
        for tamper in ['payload-hash', 'path', 'dimensionful-reduced-work']:
            bad = copy.deepcopy(obj)
            if tamper == 'payload-hash': bad['payload_sha256'] = '0'*64
            elif tamper == 'path': bad['payload_path'] = '../escape.json'
            else: bad['units']['shape_work'] = 'Wh'
            found = errors(bad); assert found, tamper
            checks.append({'artifact': label, 'tamper': tamper, 'rejected': True, 'structured_errors': found})
    result = {'version': 'regular-solution-unit-declarations/1.0.1', 'status': 'PASS', 'created_at': created,
        'checker_sha256': record.sha(Path(__file__)), 'original_contract_receipt_sha256': record.sha(OUT/'regular-solution-fnd.json'),
        'corrected_envelopes': envelopes, 'unit_and_payload_tamper_refusals': len(checks), 'checks': checks,
        'correction': 'Original envelope values named normalization scales. All scientific payload values are dimensionless reduced quantities. Correct declarations without changing or overwriting original envelopes or scientific results.',
        'scientific_payloads_changed': False, 'new_scientific_observations': 0}
    if check: assert path.read_bytes() == record.encoded(result)
    else: record.write(path, result)
    print({'status': 'PASS', 'corrected_unit_envelopes': len(envelopes), 'unit_and_payload_tamper_refusals': len(checks), 'scientific_payloads_changed': False})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); main(p.parse_args().check)
