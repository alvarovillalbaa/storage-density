"""Complete, exact-source tables and outward decimal displays."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/stationary-branch-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '0fa9449597bc84d6408c87904f143f64a94addcde33487808dc5dda8969ad182'
STUDY = '5dd1149946cb4c0bd2310a111977348397d06ec205bf5716e7eb2c945bfcfdc3'
AUDIT = '6685d1345c4466088224bb56b98cd0f5da5b79e6c7cd90dfeb3e95230c3ade0e'


def shown(bounds, digits=12):
    scale = 10**digits
    lo, hi = map(Q, bounds)
    numbers = [(lo*scale).__floor__(), (hi*scale).__ceil__()]
    def format_int(n):
        return ('-' if n < 0 else '') + str(abs(n)//scale) + '.' + str(abs(n)%scale).zfill(digits)
    return [format_int(n) for n in numbers]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY
    assert record.sha(STAGE / 'results/audit.json') == AUDIT
    study = record.load(STAGE / 'results/study.json')
    audit = record.load(STAGE / 'results/audit.json')
    assert audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['summary'] == study['summary']
    cards, replications, knots, examples = [], [], [], []
    for r in study['cards']:
        row = {'id': r['id'], 'w': r['w'], 'delta': r['delta'], 'status': r['status'],
               'endpoint_lo_exact': r['endpoint'][0], 'endpoint_hi_exact': r['endpoint'][1],
               'b_lo_exact': '', 'b_hi_exact': '', 'b_lo_outward': '', 'b_hi_outward': '',
               'energy_lo_exact': '', 'energy_hi_exact': '', 'energy_lo_outward': '', 'energy_hi_outward': '',
               'numeric_energy_sign': '', 'theorem_energy_sign': '', 'fundamental_global_status': ''}
        if r['status'] == 'STATIONARY_BRANCH':
            b = shown(r['b']); e = shown(r['energy_change'], 18)
            row.update(b_lo_exact=r['b'][0], b_hi_exact=r['b'][1], b_lo_outward=b[0], b_hi_outward=b[1],
                       energy_lo_exact=r['energy_change'][0], energy_hi_exact=r['energy_change'][1],
                       energy_lo_outward=e[0], energy_hi_outward=e[1], numeric_energy_sign=r['numeric_energy_sign'],
                       theorem_energy_sign='NEGATIVE', fundamental_global_status=r['fundamental_global_minimum_status'])
            if r['delta'] == '1/4' or r['w'] == '201/100':
                examples.append({'w': r['w'], 'delta': r['delta'], 'b_outward': b, 'energy_outward': e, 'numeric_energy_sign': r['numeric_energy_sign']})
            for k in r['right_half_knots']:
                knots.append({'id': r['id'], 'angle_fraction': k['angle_fraction'], 's_lo_exact': k['s'][0], 's_hi_exact': k['s'][1],
                              'c_lo_exact': k['c'][0], 'c_hi_exact': k['c'][1]})
        cards.append(row)
        views = {v['n']: v for v in r['replications']}
        for n in [1, 2, 3]:
            v = views.get(n)
            replications.append({'id': r['id'], 'n': n, 'status': r['status'],
                'b_lo_exact': v['b'][0] if v else '', 'b_hi_exact': v['b'][1] if v else '',
                'energy_lo_exact': v['energy_change'][0] if v else '', 'energy_hi_exact': v['energy_change'][1] if v else '',
                'global_status': v['global_status'] if v else 'NO_ORBIT_OF_THIS_AMPLITUDE',
                'competitor_decrement_lo_exact': v['competitor_minus_replica_energy'][0] if v else '',
                'competitor_decrement_hi_exact': v['competitor_minus_replica_energy'][1] if v else ''})
    tables = {'stationary-branch-cards.csv': cards, 'stationary-branch-replications.csv': replications, 'stationary-branch-knots.csv': knots}
    raw = {}
    for name, rows in tables.items():
        out = io.StringIO(newline='')
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)
        raw[name] = out.getvalue().encode()
    summary = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': study['summary'], 'examples': examples, 'finer_nested_intervals': audit['finer_nested_intervals'],
        'CSV_rows': {n: len(rows) for n, rows in tables.items()}, 'CSV_sha256': {n: hashlib.sha256(data).hexdigest() for n, data in raw.items()},
        'all_refused_cards_and_replication_slots_retained': True, 'energy_theorem_does_not_resolve_numerical_sign': True,
        'global_fundamental_minimum_proven': False, 'physical_validation': False, 'limits': study['limits']}
    return summary, tables, raw


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    summary, tables, raw = analyze()
    for name, data in raw.items():
        target = OUT / name
        if args.check:
            assert target.read_bytes() == data, name
        else:
            with target.open('xb') as stream:
                stream.write(data)
    target = OUT / 'stationary-branch-analysis.json'
    if args.check:
        assert target.read_bytes() == record.encoded(summary)
    else:
        record.write(target, summary)
    print({'status': 'PASS', 'CSV_rows': summary['CSV_rows'], 'summary': summary['summary']})
