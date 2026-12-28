"""Readable exact reconciliation and Header inventory; no physical parameter fit."""
import argparse
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/lfp-workbook-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '518032cacd7b279b2b4688cc1f21376730d78f878b12aae833129232a8810f2c'
STUDY = '4cb9fc80a4ddf2f21811f77e71456fb214c20df3d213121ecdaa5eccbada83eb'
AUDIT = 'da24f90e09ab9bbd45ede5677525b66f42af0e0e08fa3005a17dcd0b996dac72'


def decimal(q):
    q = F(q)
    with localcontext() as c:
        c.prec = 80
        result = str(Decimal(q.numerator) / Decimal(q.denominator))
    assert F(result) == q
    return result


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    header = record.load(STAGE / 'header-transcription.json')
    tables = {'columns': [], 'traces': d['traces'],
        'Header': [{'cell': k, **v} for k, v in header['cells'].items()],
        'merges': [{'range': v} for v in header['merged_ranges']],
        'sheets': [{'sheet': n, 'numeric_reconciliation': n in [s['sheet'] for s in d['sheets']],
            'Header_only': n == 'Header'} for n in d['workbook_sheets']]}
    for c in d['columns']:
        tables['columns'].append({**{k: v for k, v in c.items() if k != 'max_difference_witness'}, **c['max_difference_witness'],
            'max_absolute_difference_finite_decimal': decimal(c['max_absolute_difference'])})
    raw = {}
    for label, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['lfp-workbook-' + label + '.csv'] = stream.getvalue().encode()
    maxima = {unit: max(F(c['max_absolute_difference']) for c in d['columns'] if c['units'] == unit) for unit in ['h', 'V']}
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': d['counts'], 'Header_cells': d['Header_cells'], 'Header_merges': d['Header_merges'],
        'nonidentical_rational_cells': d['counts']['numeric_cells'] - d['counts']['exact_rational_equal_cells'],
        'unmatched_round15_cells': d['counts']['numeric_cells'] - d['counts']['round15_equal_cells'],
        'representation_difference_maxima': {unit: {'exact': str(v), 'finite_decimal': decimal(v)} for unit, v in maxima.items()},
        'max_timestamp_difference_s': {'exact': str(maxima['h'] * 3600), 'finite_decimal': decimal(maxima['h'] * 3600)},
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'lfp-workbook-' + k + '.csv': len(v) for k, v in tables.items()},
        'CSV_cells': sum(len(v) * len(v[0]) for v in tables.values()),
        'new_workbook_bytes': 466798, 'physical_error_bound_calibrated': False,
        'source_selected_range_or_article_rows_authenticated': False}
    return summary, tables, raw


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    summary, _, raw = analyze()
    target = OUT / 'lfp-workbook-analysis.json'
    if a.check:
        assert target.read_bytes() == record.encoded(summary)
        for name, value in raw.items():
            assert (OUT / name).read_bytes() == value
    else:
        for name, value in raw.items():
            with (OUT / name).open('xb') as f:
                f.write(value)
        record.write(target, summary)
    print(summary)
