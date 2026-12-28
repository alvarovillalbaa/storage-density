"""Compare current laws on the unchanged NASA thermal transfer cohorts."""

import argparse
from hashlib import file_digest
import importlib.util
import json
from math import fsum, isclose
from pathlib import Path

from model import calibrate, design, score, statistics


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER / 'successors/nasa-thermal-transfer-v1'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def bound_parent(protocol):
    for file, pin in protocol['parent_files_sha256'].items():
        need(digest(OWNER / file) == pin, f'unchanged parent file {file}')
    spec = importlib.util.spec_from_file_location('parent_thermal_source', PARENT / 'source.py')
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    inherited = load(PARENT / 'protocol.json')
    result = load(PARENT / 'results/study.json')
    audit = load(PARENT / 'results/audit.json')
    frozen = digest(PARENT / 'freeze.json')
    need(result['status'] == audit['status'] == 'PASS' and result['counts'] == audit['counts']
         and result['freeze_sha256'] == audit['freeze_sha256'] == frozen, 'accepted thermal parent results')
    source.source_pins(inherited)
    return source, inherited, result


def compare_baseline(tol, inherited, computed):
    need(inherited.keys() == computed.keys(), 'matched square baseline keys')
    for name, value in inherited.items():
        if name == 'records':
            for a, b in zip(value, computed[name], strict=True):
                compare_baseline(tol, a, b)
        elif name in ('operation', 'nonanchor_count'):
            need(value == computed[name], 'same complete operation or sample count')
        else:
            need(isclose(value, computed[name], rel_tol=tol, abs_tol=tol), f'parent square baseline {name}')


def pooled(rows, arms):
    groups = {}
    for row in rows:
        groups.setdefault(row['target_group'], {}).setdefault(row['calibration_context'], []).append(row)
    return {group: {context: {arm: fsum(row['scores'][arm]['macro_RMSE_K'] for row in selected) / len(selected)
                              for arm in arms} for context, selected in contexts.items()}
            for group, contexts in groups.items()}


def analyze(protocol, pin, parent, records, identities):
    need(parent['source_identity'] == identities, 'same measured channels, row counts, and cells')
    scale = protocol['current_scale_A']
    taus = sorted({row['selected_tau_s'] for row in parent['results']})
    moments = {cell: {tau: [statistics(design(r, tau, scale), r.temperature) for r in batch]
                      for tau in taus} for cell, batch in records.items()}
    fits = []
    for role in parent['results']:
        target = role['target_cell']
        context = role['calibration_context']
        group = identities[target]['group']
        training = [c for c in records if c != target and
                    (identities[c]['group'] == group) == (context == 'within_condition')]
        need(context in ('within_condition', 'cross_condition') and role['training_cells'] == training and
             role['target_group'] == group, 'same held-out parent training membership')
        tau = role['selected_tau_s']
        separation, cards = calibrate([s for cell in training for s in moments[cell][tau]],
                                      protocol['minimum_relative_determinant'])
        batch = records[target]
        rows = [tuple(design(record, tau, scale)) for record in batch]
        evaluations = {name: score(batch, rows, card) for name, card in cards.items()}
        compare_baseline(protocol['audit_tolerance'], role['evaluation']['heating_and_loss'], evaluations['square'])
        fits.append({'target_cell': target, 'target_group': group, 'calibration_context': context, 'tau_s': tau,
                     'training_cells': training, 'relative_gram_determinant': separation,
                     'fits': cards, 'scores': evaluations})
    counts = dict(parent['counts'])
    need(len(fits) == counts['calibration_roles'] == 16 and all(list(r['fits']) == protocol['arms'] for r in fits),
         'complete matching roles')
    return {'status': 'PASS', 'version': protocol['version'], 'freeze_sha256': pin, 'counts': counts,
            'group_mean_cell_RMSE_K': pooled(fits, protocol['arms']), 'results': fits}


def main():
    from audit import verify

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('capture', 'replay', 'preflight'))
    parser.add_argument('--freeze-sha256')
    args = parser.parse_args()
    protocol = load(HERE / 'protocol.json')
    source, parent_protocol, parent = bound_parent(protocol)
    if args.mode == 'preflight':
        print(json.dumps({'status': 'PASS', 'parent_counts': parent['counts']}))
        return
    pin, frozen = args.freeze_sha256, HERE / 'freeze.json'
    need(digest(frozen) == pin, 'external anchor for frozen design')
    manifest = load(frozen)
    need(manifest['version'] == protocol['version'] and manifest['before_first_calculation'], 'registered version')
    for file, expected in manifest['files_sha256'].items():
        need(digest(HERE / file) == expected, f'unchanged study file {file}')
    capture, out = args.mode == 'capture', HERE / 'results'

    def retain(name, value):
        path, blob = out / f'{name}.json', source.encoded(value)
        if capture:
            with path.open('xb') as stream:
                stream.write(blob)
        else:
            need(path.read_bytes() == blob, f'identical replay of {name}')

    if capture:
        out.mkdir()
        retain('first-attempt', {'exclusive': True, 'freeze_sha256': pin})
    report = analyze(protocol, pin, parent, *source.read_records(parent_protocol))
    retain('study', report)
    retain('audit', verify(protocol, report, *source.read_records(parent_protocol, independent=True), parent))
    print(json.dumps({'status': 'PASS', 'counts': report['counts'],
                      'scientific_sha256': {key: digest(out / f'{key}.json') for key in ('study', 'audit')}}))


if __name__ == '__main__':
    main()
