"""Exact complete-trace certificate, dual and budget tables."""
import argparse
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/sensor-affinity-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record
import source

FREEZE = '918273bcf950abc96f972b6158a5d99ffe652df84b6421c0d911436dbaf6361f'
STUDY = '38aea0082da37d436be832df6f20383ef0cfbbc4d0363dd739d335acc64acc59'
AUDIT = 'e9d4cc3a5b208e690710d643ff147d0285d73f2d41a8afb2e05c28aa75bd140e'


def bracket(q, places=9):
    value = Q(q)*10**places
    lo = value.numerator//value.denominator
    hi = -((-value.numerator)//value.denominator)
    def decimal(n):
        sign = '-' if n < 0 else ''
        whole, part = divmod(abs(n), 10**places)
        return sign+str(whole)+'.'+str(part).zfill(places)
    return [decimal(lo), decimal(hi)]


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    protocol = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    study, audit = [record.load(STAGE/n) for n in ['results/study.json', 'results/audit.json']]
    assert study['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['counts'] == study['counts']
    source.accepted()
    fits, duals = [], []
    for row in study['rows']:
        lo, hi = bracket(Q(row['minimum_uniform_residual_V'])*1000)
        fits.append({k: row[k] for k in ['rest_label_minutes', 'source_rows', 'slope_V_per_V', 'offset_V',
            'minimum_uniform_residual_V', 'positive_extreme_source_row', 'negative_extreme_source_row']}|
            {'minimum_residual_mV_lower': lo, 'minimum_residual_mV_upper': hi, 'dual_point_count': len(row['dual'])})
        for point in row['dual']:
            duals.append({'rest_label_minutes': row['rest_label_minutes'], **point})
    budgets = study['budget_decisions']
    tables = {'sensor-affinity-fits.csv': fits, 'sensor-affinity-duals.csv': duals, 'sensor-affinity-budgets.csv': budgets}
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': study['counts'], 'independent_checks': audit['independent_checks'], 'fits': fits,
        'CSV_rows': {n: len(rows) for n, rows in tables.items()}, 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows),
        'new_measurements': 0, 'calibrated_heat_flow_or_temperature': False, 'physical_clock_synchronization': False,
        'sensor_error_budget_calibrated': False, 'native_admission': False, 'physical_validation': False, 'limits': protocol['limits']}
    return result, {name: csv_bytes(rows) for name, rows in tables.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    value, payloads = analyze()
    payloads['sensor-affinity-analysis.json'] = record.encoded(value)
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print({'status': 'PASS', 'counts': value['counts'], 'CSV_rows': value['CSV_rows'], 'CSV_cells': value['CSV_cells']})
