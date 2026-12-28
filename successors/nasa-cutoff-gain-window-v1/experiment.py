"""Find exact limits on scalar gain transfer from nominal 1 A to 2 A."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import importlib.util
import json
from math import isclose, isfinite
from pathlib import Path
import sys

from audit import enumerate_gains, membership, observed_crossing, sweep_levels
from windows import best_gain, censored_cap, gain_window, observed_stop, score

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'nasa-cutoff-holdout-v1'

spec = importlib.util.spec_from_file_location('frozen_holdout', PARENT / 'study.py')
holdout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(holdout)
from records import digest, encoded, load, reopen, require


def load_source(protocol):
    receipt_path = OWNER / 'docs/results/2026/11-25/nasa-cutoff-holdout-verification.json'
    require(digest(receipt_path) == protocol['parent_owner_receipt_sha256'], 'pinned holdout receipt')
    receipt = load(receipt_path)
    require(receipt['status'] == 'PASS' and receipt['discharges'] == 100, 'accepted source evidence')
    for name, sha in receipt['files_sha256'].items():
        require(digest(OWNER / name) == sha, f'parent evidence disagrees at {name}')
    parent = load(PARENT / 'protocol.json')
    prior, thermal, settings, identity, models = holdout.prior_inputs(parent)
    previous = load(PARENT / 'results/study.json')
    calibration = load(holdout.CALIBRATION / 'results/study.json')
    require(parent['threshold_V'] == protocol['threshold_V'] and parent['timely_s'] == protocol['half_window_s'],
            'inherit exact threshold and timing screen')
    return (parent, prior, thermal, settings, identity, models, previous, calibration)


def collect(protocol, source, independent=False):
    parent, _, thermal, settings, identity, models, previous, calibration = source
    (fit_cells, target_cells) = protocol['cohorts']['nominal_1_A'], protocol['cohorts']['nominal_2_A']
    loaded_fit = reopen(thermal, settings, identity, independent)
    loaded_targets = holdout.read_holdout(parent, thermal, identity, independent)
    require(set(loaded_targets) == set(target_cells) and
            set(fit_cells) == set(parent['source_groups']['constant_4C']), 'complete nominal source cohorts')
    electrical = holdout.kernels()
    cutoff = Q(float(protocol['threshold_V']))
    spread = protocol['half_window_s']
    windows = sweep_levels if independent else gain_window
    crossing = observed_crossing if independent else observed_stop
    cohorts = {}
    for label, cells in protocol['cohorts'].items():
        cohort = {}
        for cell in cells:
            new_cell = cell in loaded_targets
            inputs = loaded_targets[cell]['rows'] if new_cell else loaded_fit[cell]
            base = previous['cells'][cell]['records'] if new_cell else calibration['records'][cell]
            rows = []
            for item, prior in zip(inputs, base, strict=True):
                require(item['operation_index'] == prior['operation'], 'same ordered discharge')
                if new_cell:
                    require(item['trace_sha256'] == prior['trace_sha256'], 'same held-out channel trace')
                time = list(map(Q, item['t']))
                voltage = list(map(Q, item['v']))
                stop = crossing(time, voltage, cutoff) if len(time) >= 2 else None
                if len(time) < 2:
                    state = 'insufficient_samples'
                elif stop is None:
                    state = 'right_censored'
                elif stop == time[0]:
                    state = 'at_or_below_initial'
                else:
                    state = 'crossed'
                inherited = prior['observed' if new_cell else 'measured']
                require(state == inherited['status'], 'exact model geometry preserves measured disposition')
                if state == 'crossed':
                    require(isclose(float(stop-time[0]), inherited['elapsed_s'], abs_tol=1e-8, rel_tol=1e-8),
                            'matched observed crossing time')
                by_model = {}
                for name, card in models.items():
                    window, cap = None, None
                    if state in ('crossed', 'right_censored'):
                        values = holdout.predict(item, name, card, electrical)
                        require(len(values) == len(time) and values[0] == item['v'][0] and all(map(isfinite, values)),
                                'same finite voltage shape with measured anchor')
                        curve = list(map(Q, values))
                        if state == 'crossed':
                            a, b = max(time[0], stop-spread), min(time[-1], stop+spread)
                            window = windows(time, curve, cutoff, a, b)
                        elif independent:
                            peak = max(curve[0]-value for value in curve)
                            cap = (curve[0]-cutoff)/peak if peak else None
                        else:
                            cap = censored_cap(curve, cutoff)
                    by_model[name] = (window, cap)
                rows.append({'operation': item['operation_index'], 'observed': state, 'models': by_model})
            cohort[cell] = rows
        require(sum(map(len, cohort.values())) == protocol['expected_records'][label], 'complete archive roster')
        cohorts[label] = cohort
    return cohorts


def constraints(rows, model):
    pairs = [item['models'][model] for item in rows]
    return [w for w, _ in pairs if w is not None], [g for _, g in pairs if g is not None]


def optimum(windows, caps, optimize):
    gain, hits = optimize(windows, caps)
    return {'gain': gain, 'timely': hits, 'false_crossings': score(windows, caps, gain)[1]}


def summarize(cohorts, source, independent=False):
    _, _, _, _, _, models, prior, _ = source
    select = enumerate_gains if independent else best_gain
    fit, target = [cohorts[name] for name in ('nominal_1_A', 'nominal_2_A')]
    past = [row for batch in fit.values() for row in batch]
    exposed = [row for batch in target.values() for row in batch]
    summary = {'observed': {label: dict(Counter(row['observed'] for batch in cells.values() for row in batch))
                            for label, cells in cohorts.items()}, 'models': {}}
    for model in models:
        a, c1 = constraints(past, model)
        b, c2 = constraints(exposed, model)
        training = optimum(a, c1, select)
        factor = training['gain']
        result = {'nominal_1_A': {'individually_reachable': len(a), 'no_false_stops': training,
                                  'uncensored_objective': optimum(a, c1, lambda w, _: select(w, ()))},
                  'nominal_2_A': {'individually_reachable': len(b), 'no_false_stops': optimum(b, c2, select),
                                  'uncensored_objective': optimum(b, c2, lambda w, _: select(w, ()))}}
        per_cell = {}
        for cell, rows in target.items():
            windows, caps = constraints(rows, model)
            hits, false = score(windows, caps, factor)
            per_cell[cell] = {'observed_crossings': sum(row['observed']=='crossed' for row in rows),
                              'individually_reachable': len(windows),
                              'no_false_stops': optimum(windows, caps, select),
                              'transferred': {'timely': hits, 'false_crossings': false}}
        hits, false = score(b, c2, factor)
        result['transferred'] = {'gain': factor, 'timely': hits, 'false_crossings': false}
        result['nominal_2_A']['cell_specific_sum'] = sum(c['no_false_stops']['timely'] for c in per_cell.values())
        result['nominal_2_A']['cells'] = per_cell
        earlier = {}
        for arm, gain in prior['gains'][model].items():
            hits, false = score(b, c2, Q(gain))
            earlier[arm] = {'gain': Q(gain), 'timely': hits, 'false_crossings': false}
            old = prior['summary']['models'][model][arm]
            require((hits, false) == (old['within_60_s'], old['dispositions'].get('predicted_only', 0)),
                    'exact gain geometry reproduces prior fixed arms')
        result['previous_gains_on_nominal_2_A'] = earlier
        summary['models'][model] = result
    return summary


def encode_rationals(item):
    if isinstance(item, Q):
        return str(item)
    if isinstance(item, (tuple, list)):
        return [encode_rationals(x) for x in item]
    if isinstance(item, dict):
        return {name: encode_rationals(value) for name, value in item.items()}
    return item


def independent_check(protocol, source, registered, summary):
    replay = collect(protocol, source, independent=True)
    require(replay == registered, 'independent first-attained-level construction agrees on every endpoint')
    require(summarize(replay, source, independent=True) == summary,
            'direct gain partition enumeration reproduces all extrema and transferred counts')
    rows = [row for cohort in replay.values() for cell in cohort.values() for row in cell]
    return {'status': 'PASS', 'records': len(rows),
            'model_record_roles': sum(len(row['models']) for row in rows),
            'finite_timing_intervals_checked': sum(w is not None for row in rows for w, _ in row['models'].values()),
            'censor_caps_checked': sum(cap is not None for row in rows for _, cap in row['models'].values()),
            'model_vertices': 'identical frozen binary64 predictions with independent source channel decoding',
            'endpoints': 'exact rational first-attained-level segments',
            'maximum_checks': 'direct evaluation of endpoints and open gain slabs'}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('capture', 'replay'))
    cli.add_argument('--freeze-sha256', required=True)
    args = cli.parse_args()
    pin = digest(HERE / 'freeze.json')
    require(pin == args.freeze_sha256, 'externally pinned execution')
    freeze = load(HERE / 'freeze.json')
    protocol = load(HERE / 'protocol.json')
    require(freeze['before_first_calculation'] and freeze['version'] == protocol['version'], 'registered protocol')
    for name, sha in freeze['files_sha256'].items():
        require(digest(HERE / name) == sha, f'unchanged frozen file {name}')
    out = HERE / 'results'
    capture = args.mode == 'capture'

    def retain(name, value):
        path = out / f'{name}.json'
        data = encoded(encode_rationals(value))
        if capture:
            with path.open('xb') as stream:
                stream.write(data)
        else:
            require(path.read_bytes() == data, f'byte-identical {name}')

    if capture:
        out.mkdir()
        retain('first-attempt', {'freeze_sha256': pin, 'exclusive': True})
    source = load_source(protocol)
    cohorts = collect(protocol, source)
    summary = summarize(cohorts, source)
    retain('study', {'status': 'PASS', 'freeze_sha256': pin, 'summary': summary, 'cohorts': cohorts})
    retain('audit', {'freeze_sha256': pin, **independent_check(protocol, source, cohorts, summary)})
    print(json.dumps({'status': 'PASS', 'freeze_sha256': pin,
                      'scientific_sha256': {name: digest(out/f'{name}.json') for name in ('study', 'audit')}}))


if __name__ == '__main__':
    main()
