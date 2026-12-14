"""Exact readback tables; retain the absence of a stronger source bound."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/relaxation-differences-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import records
FREEZE = '526a7cac27fb8b2dbe7345fbd4fe15fff5adb40a833156ae38f1d5d0a2e6b3c4'
STUDY = '653013f9c765f62e51320fcca8903199cd04ea8fd17852826f44d023ca57a49b'
AUDIT = '5f2d1ac449daa56cd1ac2adb16185123b0e13bb15d92950cbd830c15599653fa'


def outward(value, places=12):
    value = Q(value)
    scale = 10 ** places
    lo = value.numerator * scale // value.denominator
    hi = -((-value.numerator * scale) // value.denominator)
    def show(n):
        return ('-' if n < 0 else '') + str(abs(n) // scale) + '.' + str(abs(n) % scale).zfill(places)
    return show(lo), show(hi)


def analyze():
    records.checked(FREEZE)
    assert records.sha(STAGE / 'results/study.json') == STUDY and records.sha(STAGE / 'results/audit.json') == AUDIT
    s = records.load(STAGE / 'results/study.json')
    assert s['status'] == 'PASS'
    group_rows, window_rows, screen_rows = [], [], []
    for r in s['groups']:
        lo, hi = outward(1000 * Q(r['maximum_necessary_error_V']))
        group_rows.append({'fit_id': r['fit_id'], 'order': r['order'], 'source_index_stride': r['source_index_stride'],
                           'stencils': r['stencils'], 'negative_margins': r['negative_margins'],
                           'necessary_error_V_exact': r['maximum_necessary_error_V'], 'necessary_error_mV_lower': lo, 'necessary_error_mV_upper': hi,
                           'first_critical_source_index': r['critical_witness']['source_indices'][0], 'ordered_margin_sha256': r['ordered_margin_sha256']})
    for r in s['windows']:
        old = outward(1000 * Q(r['parent_shape_minimum_error_V']))
        new = outward(1000 * Q(r['selected_higher_order_lower_bound_V']))
        window_rows.append({'trace_id': r['trace_id'], 'window_id': r['window_id'], 'parent_shape_error_V_exact': r['parent_shape_minimum_error_V'],
                            'higher_order_bound_V_exact': r['selected_higher_order_lower_bound_V'], 'parent_shape_error_mV_lower': old[0],
                            'parent_shape_error_mV_upper': old[1], 'higher_order_bound_mV_lower': new[0], 'higher_order_bound_mV_upper': new[1],
                            'combined_necessary_error_V_exact': r['combined_necessary_error_V'], 'strictly_stronger_than_parent': r['strictly_stronger_than_parent']})
    for r in s['budget_screens']:
        screen_rows.append(dict(r))
    summaries = []
    for w in records.load(STAGE / 'inputs.json')['windows']:
        for budget in records.load(STAGE / 'inputs.json')['uniform_error_budgets_V']:
            rows = [r for r in s['budget_screens'] if r['fit_id'].endswith(':' + w['id']) and Q(r['allowance_V']) == Q(budget)]
            summaries.append({'window_id': w['id'], 'allowance_V': budget, 'source_traces': len(rows),
                              'parent_shape_pass': sum(r['parent_shape_compatible'] for r in rows),
                              'selected_necessary_pass': sum(r['status'] == 'PASS_SELECTED_NECESSARY_TESTS_ONLY' for r in rows),
                              'refused': sum(r['status'] == 'POSITIVE_MODE_REFUTED_FOR_BUDGET' for r in rows),
                              'new_refusals': sum(r['newly_refuted_after_parent_shape_pass'] for r in rows)})
    tables = {'relaxation-differences-groups.csv': group_rows, 'relaxation-differences-windows.csv': window_rows, 'relaxation-differences-budgets.csv': screen_rows}
    payloads = {}
    for name, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        payloads[name] = stream.getvalue().encode()
    analysis = {'status': 'PASS', 'version': records.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
                'counts': s['counts'], 'summaries': summaries, 'CSV_rows': {n: len(v) for n, v in tables.items()},
                'counterexample_necessary_error_mV_outward': outward(Q(5, 18)),
                'parent_shape_verification_shared': True, 'newly_independent_physical_evidence': False,
                'joint_RC_minimum_error_solved': False, 'passive_RC_existence_established': False, 'physical_validation': False}
    return analysis, tables, payloads


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    result, tables, raw = analyze()
    raw['relaxation-differences-analysis.json'] = records.encoded(result)
    for name, payload in raw.items():
        if args.check:
            assert (OUT / name).read_bytes() == payload
        else:
            with (OUT / name).open('xb') as f:
                f.write(payload)
    print({'status': 'PASS', 'CSV_rows': sum(map(len, tables.values())), 'counts': result['counts']})
