"""New Newton-recursion audit; inherited source/shape verification is explicit."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import records


def divided(times, values):
    row = list(map(F, values))
    for level in range(1, len(times)):
        row = [(row[j + 1] - row[j]) / (times[j + level] - times[j]) for j in range(len(row) - 1)]
    return row[0]


@lru_cache(maxsize=16384)
def coefficients(relative):
    n = len(relative)
    raw = [(-1) ** (n - 1) * divided(relative, [int(j == m) for j in range(n)]) for m in range(n)]
    norm = sum(map(abs, raw))
    return tuple(v / norm for v in raw), norm


def scan(times, values, k, stride, first=0):
    maximum = F(-1)
    negatives = 0
    hasher = hashlib.sha256()
    witness = None
    for start in range(len(times) - k * stride):
        idx = [start + j * stride for j in range(k + 1)]
        ts = [times[j] for j in idx]
        ys = [values[j] for j in idx]
        a, norm = coefficients(tuple(t - ts[0] for t in ts))
        margin = (-1) ** k * divided(ts, ys) / norm
        eta = max(F(0), -margin)
        hasher.update(records.encoded([first + start, margin]))
        negatives += margin < 0
        if eta > maximum:
            maximum = eta
            perturb = [eta if v > 0 else -eta for v in a]
            assert sum(a) == 0 and sum(map(abs, a)) == 1
            assert sum(v * y for v, y in zip(a, ys)) == margin
            if eta:
                assert sum(v * (y + e) for v, y, e in zip(a, ys, perturb)) == 0
            witness = {'source_indices': [first + j for j in idx], 'normalized_signed_coefficients': a,
                       'oriented_margin_V': margin, 'necessary_error_V': eta,
                       'single_halfspace_attaining_perturbations_V': perturb}
    assert witness is not None
    return {'order': k, 'source_index_stride': stride, 'stencils': len(times) - k * stride,
            'negative_margins': negatives, 'maximum_necessary_error_V': maximum,
            'ordered_margin_sha256': hasher.hexdigest(), 'critical_witness': witness}


def counterexample(inp):
    ts = list(map(F, inp['counterexample_times_h']))
    assert ts == [F(0), F(1, 3), F(2, 3), F(1)]
    p = list(map(F, inp['counterexample_polynomial_V']))
    assert p == [F(4), F(-2), F(1, 4), F(1, 100)]
    ys = []
    for t in ts:
        v = F(0)
        for c in reversed(p):
            v = v * t + c
        ys.append(v)
    r = scan(ts, ys, 3, 1)
    assert F(r['maximum_necessary_error_V']) == F(1, 3600)
    # y''=1/2+3t/50>0 makes y' increasing; its maximum at1 is-147/100.
    return {'times_h': ts, 'oriented_values_V': ys, 'first_derivative_bounds_V_per_h': [F(-2), F(-147, 100)],
            'second_derivative_bounds_V_per_h2': [F(1, 2), F(14, 25)], 'third_derivative_V_per_h3': F(3, 50),
            'third_order_test': r, 'decreasing_convex_on_whole_interval': True,
            'positive_RC_exact_interpolant_possible': False, 'authored_not_source_data': True, 'joint_RC_minimum_error_solved': False}


def verify(study, pin):
    records.checked(pin)
    inp = records.load(records.HERE / 'inputs.json')
    _, inherited = records.legacy()
    traces = inherited.source()
    old = {r['fit_id']: r for r in records.load(records.PARENT / 'results/study.json')['window_fits']}
    groups, windows, screens, metadata = [], [], [], []
    inherited_points = 0
    for trace in traces:
        metadata.append({k: v for k, v in trace.items() if k not in ['times', 'voltages']})
        for window in inp['windows']:
            first = window['first_source_index']
            times = trace['times'][first:]
            values = [v if trace['conditioning'] == 'charge' else -v for v in trace['voltages'][first:]]
            name = trace['id'] + ':' + window['id']
            inherited_points += inherited.primal_dual(old[name], times, values)[0]
            selected = []
            for order in inp['orders']:
                for stride in inp['source_index_strides']:
                    result = dict(scan(times, values, order, stride, first), fit_id=name, trace_id=trace['id'], window_id=window['id'])
                    groups.append(result)
                    selected.append(result)
            higher = max(r['maximum_necessary_error_V'] for r in selected)
            shape = F(old[name]['minimum_uniform_error_V'])
            bound = max(shape, higher)
            windows.append({'fit_id': name, 'trace_id': trace['id'], 'window_id': window['id'], 'first_source_index': first,
                            'parent_shape_minimum_error_V': shape, 'selected_higher_order_lower_bound_V': higher,
                            'combined_necessary_error_V': bound, 'strictly_stronger_than_parent': higher > shape,
                            'joint_optimum_or_RC_existence_established': False})
            for budget in map(F, inp['uniform_error_budgets_V']):
                screens.append({'fit_id': name, 'allowance_V': budget, 'parent_shape_compatible': shape <= budget,
                                'status': 'PASS_SELECTED_NECESSARY_TESTS_ONLY' if bound <= budget else 'POSITIVE_MODE_REFUTED_FOR_BUDGET',
                                'newly_refuted_after_parent_shape_pass': shape <= budget < bound})
    counts = {'source_traces': len(traces), 'source_samples': sum(len(t['times']) for t in traces), 'windows': len(windows),
              'groups': len(groups), 'selected_constraints': sum(r['stencils'] for r in groups),
              'negative_selected_margins': sum(r['negative_margins'] for r in groups),
              'windows_with_stronger_lower_bound': sum(r['strictly_stronger_than_parent'] for r in windows),
              'budget_screens': len(screens), 'screen_statuses': dict(Counter(r['status'] for r in screens)),
              'newly_refuted_budget_screens': sum(r['newly_refuted_after_parent_shape_pass'] for r in screens)}
    expected = {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'source_binding_sha256': records.sha(records.HERE / 'source-binding.json'),
                'parent_study_sha256': records.sha(records.PARENT / 'results/study.json'), 'parent_audit_sha256': records.sha(records.PARENT / 'results/audit.json'),
                'counts': counts, 'source_traces': metadata, 'groups': groups, 'windows': windows, 'budget_screens': screens,
                'authored_counterexample': counterexample(inp), 'parent_shape_verification_shared': True, 'budgets_are_authored': True,
                'new_measurements': 0, 'new_source_bodies': 0, 'passive_RC_existence_established': False, 'joint_RC_minimum_error_solved': False,
                'equilibrium_voltage_identified': False, 'physical_validation': False, 'energy_or_pack_performance_established': False, 'operating_authority': 'none'}
    assert study == records.pack(expected), 'complete report mismatch'
    assert inherited_points == 40014 and counts['selected_constraints'] == 232146 and counts['groups'] == 324
    return {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': pin,
            'study_sha256': records.sha(records.HERE / 'results/study.json'), 'counts': counts,
            'independently_reconstructed_margins': counts['selected_constraints'], 'independently_reconstructed_group_witnesses': len(groups),
            'legacy_shape_verification_shared': True, 'inherited_primal_points_rechecked': inherited_points,
            'new_primary_model_or_study_imported': False, 'shared_source_provenance_serialization_and_written_proof': True,
            'formal_proof_assistant': False, 'passive_RC_existence_established': False, 'physical_validation': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True)
    p.add_argument('--audit-sha256')
    args = p.parse_args()
    assert records.sha(records.HERE / 'results/study.json') == args.study_sha256
    obj = verify(records.load(records.HERE / 'results/study.json'), args.freeze_sha256)
    path = records.HERE / 'results/audit.json'
    if args.mode == 'capture':
        records.write(path, obj)
    elif records.sha(path) != args.audit_sha256 or path.read_bytes() != records.encoded(obj):
        raise ValueError('exact audit replay')
    print({'status': 'PASS', 'mode': args.mode, 'sha256': records.sha(path), 'counts': obj['counts']})
