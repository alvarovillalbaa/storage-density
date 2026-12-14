"""FND-01 envelope/raw integrity, separate from physical identification."""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/rc-excitation-v1'
OUT = OWNER / 'docs/results/2026/11-18'
sys.path.insert(0, str(STAGE))
from common import VERSION, checked, encoded, load, sha
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
from research_contracts import validate

FREEZE = '47c57e7381d33a6e54b00dc7c08c7b1b7c858a24a7a28c7bd092f4af73275fed'


def main(check):
    checked(FREEZE); analysis = load(OUT / 'rc-excitation-analysis.json'); assert analysis['status'] == 'PASS'
    payloads = {'freeze': STAGE / 'freeze.json', 'source-binding': STAGE / 'source-binding.json', 'study': STAGE / 'results/study.json',
                'audit': STAGE / 'results/independent.json', 'analysis': OUT / 'rc-excitation-analysis.json'}
    denials = []
    for name, path in payloads.items():
        target = OUT / ('rc-excitation-' + name + '.artifact.json')
        if check: record = load(target)
        else:
            record = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:rc-excitation:1.0.0:' + name, 'project_id': 'EN-02',
                      'artifact_type': 'RCExcitation' + name.title().replace('-', ''), 'producer_version': VERSION,
                      'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': sha(path), 'payload_schema': 'en02/rc-excitation-' + name + '/1.0.0',
                      'evidence_class': 'derived', 'units': {'resistance': 'ohm', 'voltage': 'V', 'sensitivity': 'V/ohm', 'time': 's', 'charge': 'Ah'},
                      'provenance': {'created_at': datetime.now(timezone.utc).isoformat(), 'producer_revision': 'sha256:' + FREEZE,
                                     'source_refs': ['urn:sha256:' + sha(STAGE / 'source-binding.json')], 'parent_artifact_ids': []},
                      'limitations': ['Same112exposed input histories;no new cells,measurements or untouched confirmation. Observed voltage labels are excluded from new projection.',
                                      'Tau100s and inherited charge family remain fixed. Input sensitivity is conditional on hypothetical shared within-cell coefficients and free signed initial-state cards.',
                                      'Signed nonnegative-card witnesses are model-to-model RMS comparisons,not measured parameter confidence or physical resistance/state identification.',
                                      'Unconstrained compensation crossing nonnegative coefficient boundaries is denied as an admitted witness;no constrained optimum follows.',
                                      'Numerical audit shares source decoding,written definitions and frozen parameter packet;no formal accumulated-error enclosure or physical validity.',
                                      'FND checks schema/semantics and raw-byte integrity only. No pack/thermal/lifetime qualification,source export,fresh installation,publication or operating authority.']}
            errors = validate(record, 'artifact', root=OWNER)
            if errors: raise AssertionError(errors)
            with target.open('xb') as stream: stream.write(encoded(record))
        errors = validate(record, 'artifact', root=OWNER)
        if errors: raise AssertionError(errors)
        assert record['payload_sha256'] == sha(path) and record['producer_version'] == VERSION
        for field, value in [('payload_sha256', '0' * 64), ('payload_path', '../escape.json'), ('producer_version', 'main')]:
            bad = deepcopy(record); bad[field] = value; errors = validate(bad, 'artifact', root=OWNER); assert errors
            denials.append({'artifact': name, 'field': field, 'codes': sorted({e['code'] for e in errors})})
    result = {'status': 'PASS', 'envelopes': 5, 'tamper_rejections': len(denials), 'checks': denials,
              'scope': 'FND-01 envelope and raw integrity only', 'fresh_installation': False, 'physical_parameters_identified': False}
    target = OUT / 'rc-excitation-fnd.json'
    if check: assert target.read_bytes() == encoded(result)
    else:
        with target.open('xb') as stream: stream.write(encoded(result))
    print({key: result[key] for key in ('status', 'envelopes', 'tamper_rejections')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); main(parser.parse_args().check)
