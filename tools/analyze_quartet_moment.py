"""Pinned complete cohort summaries; preserve the null incremental finding."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
BASE = OWNER / 'successors/quartet-moment-v1'
STAGE = BASE / 'normalization-v1.0.1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import record
FREEZE = '6f7ee07dcdf7e0ac98e35cd3d4829f96d05d2e856369303f017bc90f13d44cf0'
STUDY = '17289936227dabe51f14dc3c19257cf812a03f667bd969222bafc0f952a08ae0'
AUDIT = '0b3c2972df81546a5af4918beca7bfe794e7e617a36e3cfc4a800e9049d4d473'


def csv_bytes(rows):
    cols = list(rows[0])
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, cols, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    r = record.load(STAGE / 'results/study.json')
    a = record.load(STAGE / 'results/audit.json')
    assert r['counts'] == a['counts'] and a['study_sha256'] == STUDY and r['status'] == a['status'] == 'PASS'
    inp = record.load(STAGE / 'inputs.json')
    aggregate = []
    for wi, w in enumerate(inp['windows']):
        for b in inp['uniform_error_budgets_V']:
            selected = [s for s in r['window_budget_screens'] if s['window'] == wi and s['allowance_V'] == b]
            assert len(selected) == 18
            aggregate.append({'window_id': w['id'], 'allowance_V': b, 'traces': len(selected),
                'old_shape_refuted': sum(s['old_shape_refuted'] for s in selected),
                'new_local_refuted': sum(s['status'] == 'ARBITRARY_POSITIVE_SPECTRUM_REFUTED' for s in selected),
                'additional_exclusions': sum(s['additional_to_old_shape'] for s in selected),
                'not_excluded_local_closures': sum(s['status'] == 'NOT_EXCLUDED_BY_SELECTED_LOCAL_CLOSURES' for s in selected),
                'eligible_quartets': sum(s['eligible_quartets'] for s in selected),
                'refuted_quartets': sum(s['refuted_quartets'] for s in selected)})
    lag_rows = []
    for g in r['groups']:
        lag_rows.append({k: v for k, v in g.items() if k not in ['refuted', 'first_refuted_start']} |
            {f'refuted_budget_{j}': g['refuted'][j] for j in range(3)} |
            {f'first_refuted_start_budget_{j}': '' if g['first_refuted_start'][j] is None else g['first_refuted_start'][j] for j in range(3)})
    screens = [{k: int(v) if isinstance(v, bool) else v for k, v in s.items()} for s in r['window_budget_screens']]
    tables = {'quartet-moment-lags.csv': lag_rows, 'quartet-moment-windows.csv': screens, 'quartet-moment-groups.csv': aggregate}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    theoretical = {'oriented_values_V': ['6', '3', '1', '0'], 'differences_V': ['3', '2', '1'],
        'nonincreasing': True, 'convex': True, 'moment_determinant_V2': '-1', 'positive_spectrum_closure_refuted': True,
        'source_or_measurement': False}
    first = next(g for g in r['groups'] if g['refuted'][2])
    t = record.sources()[first['trace']]
    indices = [first['first_refuted_start'][2] + n * first['stride'] for n in range(4)]
    sign = 1 if t['conditioning'] == 'charge' else -1
    y = [sign * t['voltages'][i] for i in indices]
    import importlib.util
    spec = importlib.util.spec_from_file_location('_qm_separators', BASE / 'model.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert not m.feasible(y, F(1, 1000))
    worked = {'trace_id': t['id'], 'window_id': inp['windows'][first['window']]['id'],
        'source_index_stride': first['stride'], 'indices': indices, 'printed_times_h': [str(t['times'][i]) for i in indices],
        'oriented_voltages_V': list(map(str, y)), 'allowance_V': '1/1000',
        'old_shape_already_refuted': True, 'new_exclusion_beyond_old_shape': False}
    assert sum(row['additional_exclusions'] for row in aggregate) == 0
    result = {'version': record.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'study': STUDY, 'audit': AUDIT},
        'counts': r['counts'], 'aggregate': aggregate, 'theoretical_counterexample': theoretical, 'worked_existing_refutation': worked,
        'incremental_source_result': 'NULL_no_additional_exclusion_at_registered_budgets',
        'CSV': {n: {'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b), 'rows': len(tables[n]), 'columns': len(tables[n][0])} for n, b in payloads.items()},
        'CSV_rows': sum(len(v) for v in tables.values()), 'CSV_cells': sum(len(row) for rows in tables.values() for row in rows),
        'source_candidate_rows': r['table']['rows'], 'source_candidate_cells': r['table']['rows'] * 5,
        'limitations': ['Retrospective exposed source curves;zero new measurements or independent specimens.',
            'Actual printed rational clock;clock-excluded candidates have no model disposition.',
            'Authored total-error budgets are not metrology or confidence intervals.',
            'Local closed[0,1]moment feasibility does not establish finite positive time constants or shared whole-trace realization.',
            'No equilibrium voltage,physical RC,chemistry ranking,pack performance or operating authority.',
            'Original failed scale and frozen draft navigation remain;successful evidence is under normalization-v1.0.1.'],
        'new_measurements': 0, 'physical_validation': False, 'global_trace_realization_established': False, 'operating_authority': 'none'}
    return result, tables, payloads


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    obj, tables, payloads = analyze()
    payloads['quartet-moment-analysis.json'] = record.encoded(obj)
    for n, data in payloads.items():
        if args.check:
            if (OUT / n).read_bytes() != data:
                raise ValueError('analysis readback:' + n)
        else:
            with (OUT / n).open('xb') as f:
                f.write(data)
    print({'status': 'PASS', 'groups': obj['aggregate'], 'CSV_rows': obj['CSV_rows'], 'CSV_cells': obj['CSV_cells']})
