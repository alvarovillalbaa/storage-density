"""Certify held-out-record feasibility at decline rates calibrated elsewhere."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import chain, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SLOPE = HERE.parent / 'gitt-slope-range-v1'
sys.path.insert(0, str(SLOPE))
from projection import intervals, project
from projection_source import cohort, constraints, domain, intersect, need, parent, reader
sys.path.pop(0)

sys.path.insert(0, str(HERE.parent / 'gitt-monotone-drift-v1.0.1'))
from monotone_fit import certificate
sys.path.pop(0)


def read_parent(p):
    pins = {
        SLOPE / 'freeze.json': p['parent_freeze_sha256'],
        SLOPE / 'results/study.json': p['parent_study_sha256'],
        SLOPE / 'results/audit.json': p['parent_audit_sha256'],
        OWNER / 'docs/results/2026/11-25/gitt-slope-range-verification.json': p['parent_receipt_sha256'],
    }
    for path, value in pins.items():
        need(reader.digest(path) == value, f'unchanged accepted slope result {path.name}')
    freeze, study, audit, receipt = [reader.load(path) for path in pins]
    slope_protocol = reader.load(SLOPE / 'protocol.json')
    need(study['status'] == audit['status'] == receipt['status'] == 'PASS' and
         study['freeze_sha256'] == audit['freeze_sha256'] == receipt['freeze_sha256'] == p['parent_freeze_sha256'] and
         study['counts'] == audit['counts'] == receipt['counts'] and
         freeze['before_first_calculation'] and slope_protocol['version'] == freeze['version'],
         'accepted previous slope comparison')
    for name, value in freeze['files_sha256'].items():
        need(reader.digest(SLOPE / name) == value, f'unchanged previous slope method {name}')
    protocol, rate_study = parent(slope_protocol)
    need(len(study['rows']) == len(rate_study['rows']) == p['decisions'], 'same complete cohort')
    return slope_protocol, protocol, rate_study, study


def key(row):
    return (row['rest_label_minutes'], row['pulse'], row['budget_V'])


def calibrate(rows, labels, families):
    records = defaultdict(list)
    for row in rows:
        for family, fit in zip(families, row['fits'], strict=True):
            records[(row['budget_V'], family)].append((key(row), Q(fit['rate_upper_V_per_s'])))
    cards = {}
    for target, (residual, family) in product(labels, sorted(records)):
        training = [(i, upper) for i, upper in records[residual, family] if i[0] != target]
        need(training, 'observed training roles at the registered residual')
        cap = max(value for _, value in training)
        cards[target, residual, family] = {
            'training_roles': len(training), 'cap_V_per_s': str(cap),
            'maximizers': [list(i) for i, value in training if value == cap],
        }
    return cards


def classify(box, ratios, inner, outer, cap, earlier):
    start = domain(box, ratios)
    possible, inner_used = intersect(start, chain(*inner), cap)
    if possible:
        projected = project(box, ratios, inner, outer, cap)
        old_capped, old_free = earlier['projections']
        reference = []
        for card in (old_capped, old_free):
            reference.append([list(map(Q, lo_hi)) for lo_hi in intervals(card)])
        bounds = intervals(projected)
        free_inner = reference[1][0]
        need(free_inner[0] <= bounds[0][0] <= bounds[0][1] <= free_inner[1],
             'uncapped model includes every transferred witness')
        (a, b), (c, d) = bounds
        free_outer = reference[1][1]
        local_width = reference[0][0][1] - reference[0][0][0]
        free_width = free_inner[1] - free_inner[0]
        free_outer_width = free_outer[1] - free_outer[0]
        need(free_width > 0, 'published uncapped projection has positive width')
        return {'status': 'COMPATIBLE', 'projection': projected,
                'width_V_per_sqrt_s': [b-a, d-c],
                'width_fraction_of_uncapped': [(b-a)/free_outer_width, (d-c)/free_width],
                'minimum_width_increase_vs_local_cap_V_per_sqrt_s': b-a-(reference[0][1][1]-reference[0][1][0]),
                'prior_local_inner_width_V_per_sqrt_s': local_width}
    possible, outer_used = intersect(start, chain(*outer), cap)
    if possible:
        return {'status': 'INDETERMINATE', 'outer_point': possible[0],
                'inner_supports': certificate(start, inner_used, cap)}
    return {'status': 'EXCLUDED', 'outer_supports': certificate(start, outer_used, cap)}


def counts(rows):
    report = Counter({'decisions': len(rows), 'roles': 0, 'COMPATIBLE': 0,
                      'EXCLUDED': 0, 'INDETERMINATE': 0, 'certified_narrower_than_uncapped': 0,
                      'certified_wider_than_local_cap': 0})
    for row in rows:
        for item in row['families']:
            report['roles'] += 1
            report[item['status']] += 1
            if item['status'] == 'COMPATIBLE':
                report['certified_narrower_than_uncapped'] += item['width_fraction_of_uncapped'][1] < 1
                report['certified_wider_than_local_cap'] += item['minimum_width_increase_vs_local_cap_V_per_sqrt_s'] > 0
    return dict(report)


def study(p, pin, history):
    slope_protocol, model, rate_results, slope_results = history
    families = slope_protocol['families']
    labels = sorted({r['rest_label_minutes'] for r in rate_results['rows']})
    need(labels == p['record_labels_minutes'], 'same five duration records')
    calibration = calibrate(rate_results['rows'], labels, families)
    rows = []
    for case, previous in zip(cohort(model, rate_results), slope_results['rows'], strict=True):
        meta, box, active, rest, clocks, rated = case
        need(all(previous[k] == v for k, v in meta.items()), 'same source pulse and residual')
        budget = Q(meta['budget_V'])
        scale = 1 << model['proof_bits']
        inner, outer = [constraints(active, rest, clocks, budget, scale, orientation)
                        for orientation in (True, False)]
        fitted = []
        for name, prior, old in zip(families, rated['fits'], previous['families'], strict=True):
            need(old['family'] == name and old['ratios'] == prior['ratios'], 'same history arm')
            cap = Q(calibration[meta['rest_label_minutes'], meta['budget_V'], name]['cap_V_per_s'])
            result = classify(box, prior['ratios'], inner, outer, cap, old)
            fitted.append({'family': name, 'cap_V_per_s': str(cap), **result})
        source = dict(zip(('rest_label_minutes', 'pulse', 'budget_V'), key(meta), strict=True))
        rows.append({**source, 'families': fitted})
    regimes = [{'record': label, 'budget_V': residual, 'family': family, **card}
               for (label, residual, family), card in calibration.items()]
    summary = counts(rows)
    need(summary['roles'] == p['roles'] and summary['decisions'] == p['decisions'], 'complete transfer matrix')
    return {'status': 'PASS', 'version': p['version'], 'freeze_sha256': pin, 'counts': summary,
            'calibrations': regimes, 'rows': rows}


def main():
    from verify_transfer import audit

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True)
    args = parser.parse_args()
    pin, frozen = args.freeze_sha256, HERE / 'freeze.json'
    need(reader.digest(frozen) == pin, 'externally pinned freeze')
    freeze, p = [reader.load(HERE / name) for name in ('freeze.json', 'protocol.json')]
    need(freeze['before_first_calculation'] and freeze['version'] == p['version'], 'registered version')
    for name, value in freeze['files_sha256'].items():
        need(reader.digest(HERE / name) == value, f'unchanged registered source {name}')
    prev = read_parent(p)
    capture, dest = args.mode == 'capture', HERE / 'results'

    def retain(name, value):
        raw = (json.dumps(value, sort_keys=True, default=str, separators=(',', ':')) + '\n').encode()
        path = dest / f'{name}.json'
        if capture:
            with path.open('xb') as stream:
                stream.write(raw)
        else:
            need(raw == path.read_bytes(), f'exact replay of {name}')

    if capture:
        dest.mkdir()
        retain('first-attempt', {'freeze_sha256': pin, 'exclusive': True})
    result = study(p, pin, prev)
    retain('study', result)
    retain('audit', audit(p, prev, result))
    print(json.dumps({'status': 'PASS', 'counts': result['counts'],
                      'scientific_sha256': {role: reader.digest(dest / f'{role}.json')
                                            for role in ('study', 'audit')}}, sort_keys=True))


if __name__ == '__main__':
    main()
