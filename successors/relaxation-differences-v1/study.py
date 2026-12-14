"""Complete selected higher-order tests; no sufficiency or RC-fit claim."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import model
import records


def run(pin):
    protocol = records.checked(pin)
    inp = records.load(records.HERE / 'inputs.json')
    traces = records.legacy()[0].source()
    parent = records.load(records.PARENT / 'results/study.json')
    old = {r['fit_id']: r for r in parent['window_fits']}
    groups, windows, screens, metadata = [], [], [], []
    began = time.monotonic()
    for trace in traces:
        metadata.append({k: v for k, v in trace.items() if k not in ['times', 'voltages']})
        sign = 1 if trace['conditioning'] == 'charge' else -1
        for window in inp['windows']:
            first = window['first_source_index']
            times = trace['times'][first:]
            values = [sign * v for v in trace['voltages'][first:]]
            name = trace['id'] + ':' + window['id']
            selected = []
            for order in inp['orders']:
                for stride in inp['source_index_strides']:
                    r = dict(model.group(times, values, order, stride, first), fit_id=name, trace_id=trace['id'], window_id=window['id'])
                    groups.append(r)
                    selected.append(r)
            higher = max(r['maximum_necessary_error_V'] for r in selected)
            shape = Q(old[name]['minimum_uniform_error_V'])
            necessary = max(shape, higher)
            windows.append({'fit_id': name, 'trace_id': trace['id'], 'window_id': window['id'], 'first_source_index': first,
                            'parent_shape_minimum_error_V': shape, 'selected_higher_order_lower_bound_V': higher,
                            'combined_necessary_error_V': necessary, 'strictly_stronger_than_parent': higher > shape,
                            'joint_optimum_or_RC_existence_established': False})
            for budget in map(Q, inp['uniform_error_budgets_V']):
                screens.append({'fit_id': name, 'allowance_V': budget, 'parent_shape_compatible': shape <= budget,
                                'status': 'PASS_SELECTED_NECESSARY_TESTS_ONLY' if necessary <= budget else 'POSITIVE_MODE_REFUTED_FOR_BUDGET',
                                'newly_refuted_after_parent_shape_pass': shape <= budget < necessary})
        if time.monotonic() - began > protocol['phase_wall_seconds']:
            raise ValueError('phase wall cap')
    counts = {'source_traces': len(traces), 'source_samples': sum(len(t['times']) for t in traces), 'windows': len(windows),
              'groups': len(groups), 'selected_constraints': sum(r['stencils'] for r in groups),
              'negative_selected_margins': sum(r['negative_margins'] for r in groups),
              'windows_with_stronger_lower_bound': sum(r['strictly_stronger_than_parent'] for r in windows),
              'budget_screens': len(screens), 'screen_statuses': dict(Counter(r['status'] for r in screens)),
              'newly_refuted_budget_screens': sum(r['newly_refuted_after_parent_shape_pass'] for r in screens)}
    assert (counts['source_traces'], counts['source_samples'], counts['groups'], counts['selected_constraints']) == (inp['source_traces'], inp['source_samples'], inp['groups'], inp['selected_constraints'])
    return {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'source_binding_sha256': records.sha(records.HERE / 'source-binding.json'),
            'parent_study_sha256': records.sha(records.PARENT / 'results/study.json'), 'parent_audit_sha256': records.sha(records.PARENT / 'results/audit.json'),
            'counts': counts, 'source_traces': metadata, 'groups': groups, 'windows': windows, 'budget_screens': screens,
            'authored_counterexample': model.counterexample(inp), 'parent_shape_verification_shared': True,
            'budgets_are_authored': True, 'new_measurements': 0, 'new_source_bodies': 0,
            'passive_RC_existence_established': False, 'joint_RC_minimum_error_solved': False, 'equilibrium_voltage_identified': False,
            'physical_validation': False, 'energy_or_pack_performance_established': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    args = p.parse_args()
    path = records.HERE / 'results/study.json'
    if args.mode == 'capture' and path.exists():
        raise ValueError('preserve first capture')
    if args.mode == 'replay' and records.sha(path) != args.study_sha256:
        raise ValueError('external study pin')
    obj = run(args.freeze_sha256)
    if args.mode == 'capture':
        records.write(path, obj)
    elif path.read_bytes() != records.encoded(obj):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'mode': args.mode, 'sha256': records.sha(path), 'counts': obj['counts']})
