"""Evaluate fixed voltage models and gains on four new NASA cell histories."""

import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import fsum, isfinite
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ENERGY = HERE.parent / 'nasa-cutoff-energy-v1'
CALIBRATION = HERE.parent / 'nasa-cutoff-calibration-v1'
CALIBRATION_RECEIPT_SHA = 'c283365c833df0adba4136d6d435904afa316a172925eebc22e81bb9dd5749ee'
sys.path[:0] = [str(ENERGY), str(CALIBRATION)]
from calibrate import calibrated
from cutoff_audit import check, cumulative, event
from metrics import locate, prefix
from records import bind, digest, encoded, load, reopen, require
from run import kernels, predict


def prior_inputs(protocol):
    path = OWNER / 'docs/results/2026/11-25/nasa-cutoff-calibration-verification.json'
    require(digest(path) == CALIBRATION_RECEIPT_SHA, 'verified parent calibration receipt')
    receipt = load(path)
    require(receipt['status'] == 'PASS' and receipt['counts']['cells'] == 8, 'prior fit roster')
    for name, sha in receipt['files_sha256'].items():
        require(digest(OWNER.parent / name) == sha, f'unchanged parent file {name}')
    study = load(CALIBRATION / 'results/study.json')
    thermal, settings, identity, models = bind(load(ENERGY / 'protocol.json'))
    require(set(study['calibration']) == set(identity['source_identity']) ==
            {cell for group in protocol['source_groups'].values() for cell in group},
            'exact eight historical source cells')
    for name, group in protocol['source_groups'].items():
        for cell in group:
            row = study['calibration'][cell]
            require(row['condition'] == {'pulsed_24C': '24C_pulsed', 'constant_4C': '4C_constant'}[name] and
                    set(row['within_cells']) == set(group) - {cell}, 'exact same-condition fit roster')
    return study['calibration'], thermal, settings, identity, models


def gains(protocol, old_fits, models, decimal=False):
    coefs = {}
    for name in models:
        values = {'frozen': D(1) if decimal else 1.0}
        for group, cells in protocol['source_groups'].items():
            for objective in protocol['gain_objectives']:
                numbers = [old_fits[cell]['gains'][name][objective] for cell in cells]
                require(all(isfinite(x) and x >= 0 for x in numbers), 'finite frozen nonnegative gain')
                mean = sum(map(D, numbers)) if decimal else fsum(numbers)
                values[f'{group}_{objective}'] = mean / len(cells)
        coefs[name] = values
    return coefs


def trace_digest(record):
    """Bind three complete arrays without relying on cell identifier or timestamp."""
    content = sha256()
    for key in ('t', 'v', 'i'):
        values = record[key]
        content.update(struct.pack('>I', len(values)))
        content.update(struct.pack(f'>{len(values)}d', *values))
    return content.hexdigest()


def read_holdout(protocol, thermal, prior_identity, independent=False):
    root = HERE / 'source'
    receipt = load(root / 'acquisition.json')
    path = root / 'selected-package.zip'
    require(receipt['status'] == 'PASS' and not receipt['measurement_values_read'] and
            digest(HERE / 'protocol.json') == receipt['protocol_sha256'] and
            path.stat().st_size == receipt['archive_bytes'] and digest(path) == receipt['archive_sha256'] and
            digest(root / 'SOURCE-README.txt') == receipt['documentation_sha256'],
            'previously registered archive bytes')
    mat = thermal.module('mat5')
    decode = thermal.module('reference').values if independent else lambda node: node.value
    histories = {}
    reserved = protocol['source']['cells']
    reader_keys = 'Time', 'Voltage_measured', 'Current_measured', 'Temperature_measured'
    previous_bytes = {source['member_sha256'] for source in prior_identity['source_identity'].values()}
    with ZipFile(path) as archive:
        for cell in reserved:
            name = cell + '.mat'
            info = archive.getinfo(name)
            require(not info.flag_bits & 1 and info.file_size == receipt['members'][name]['bytes'] and
                    f'{info.CRC:08x}' == receipt['members'][name]['crc32'], 'bounded registered MAT member')
            raw = archive.read(info)
            member = sha256(raw).hexdigest()
            require(member not in previous_bytes, 'new cell member identity')
            tree = mat.read(raw)
            require(tree.keys() == {cell}, 'exact source cell identity')
            operations = tree[cell].value[0]['cycle'].value
            require(0 < len(operations) <= 1024, 'bounded complete history')
            kinds = Counter(op['type'].value for op in operations)
            require(set(kinds) <= {'charge', 'discharge', 'impedance'} and kinds['discharge'] > 0,
                    'known source operation types')
            rows = []
            for index, op in enumerate(operations, 1):
                if op['type'].value != 'discharge':
                    continue
                data = op['data'].value[0]
                nodes = [data[name] for name in reader_keys]
                ambient_node = op['ambient_temperature']
                require(not any(node.imaginary for node in [*nodes, ambient_node]), 'real source channels')
                time, voltage, raw_current, temperature = [decode(node) for node in nodes]
                ambient, = decode(ambient_node)
                require(isfinite(ambient) and len(time) <= 100000 and
                        all(len(series) == len(time) and all(map(isfinite, series))
                            for series in (time, voltage, raw_current, temperature)) and
                        all(b > a for a, b in zip(time, time[1:])), 'finite aligned increasing source clock')
                row = {'operation_index': index, 't': time, 'v': voltage, 'i': [-x for x in raw_current],
                       'ambient_C': ambient}
                row['trace_sha256'] = trace_digest(row)
                rows.append(row)
            histories[cell] = {'member_sha256': member, 'operation_types': dict(kinds), 'rows': rows}
    return histories


def evaluate(record, weights, models, electrical, protocol, *, independent=False):
    t, v, i = [record[key] for key in ('t', 'v', 'i')]
    row = {'operation': record['operation_index'], 'samples': len(t),
           'ambient_C': record['ambient_C'], 'trace_sha256': record['trace_sha256']}
    if len(t) < 2:
        row['observed'] = {'status': 'insufficient_samples'}
        row['models'] = {name: {arm: {'status': 'insufficient_samples'} for arm in arms}
                         for name, arms in weights.items()}
        return row
    if independent:
        td, id_ = map(lambda xs: list(map(D, xs)), (t, i))
        limit = D(float(protocol['threshold_V']))

        def locate_curve(curve):
            return event(td, curve, id_, cumulative(td, curve, id_), limit)

        row['observed'] = locate_curve(list(map(D, v)))
    else:
        limit = float(protocol['threshold_V'])

        def locate_curve(curve):
            return locate(t, curve, i, prefix(t, curve, i), limit)

        row['observed'] = locate_curve(v)
    row['range_i_A'] = {'mean': fsum(i) / len(i), 'min': min(i), 'max': max(i)}
    row['initial_V'] = v[0]
    predicted = {}
    measured = row['observed']
    for name, model in models.items():
        base = predict(record, name, model, electrical, independent)
        require(len(base) == len(t) and base[0] == v[0] and all(isfinite(x) for x in base),
                'finite trace anchored on the first reading')
        if independent:
            anchor = D(v[0])
            base = list(map(D, base))
        predicted[name] = {}
        for arm, gain in weights[name].items():
            if arm == 'frozen':
                curve = base
            elif independent:
                curve = [anchor - gain * (anchor - value) for value in base]
            else:
                curve = calibrated(base, gain)
            outcome = locate_curve(curve)
            obs, est = measured['status'], outcome['status']
            result = {'forecast': outcome}
            if obs == est == 'crossed':
                delta = outcome['elapsed_s'] - measured['elapsed_s']
                result.update(status='paired', time_error_s=delta, timely=abs(delta) <= protocol['timely_s'],
                              energy_error_Wh=outcome['energy_Wh'] - measured['energy_Wh'])
            elif obs == 'at_or_below_initial':
                require(obs == est, 'same measured initial voltage')
                result['status'] = obs
            else:
                result['status'] = ('observed_only' if obs == 'crossed' else
                                    'predicted_only' if est == 'crossed' else 'both_censored')
            predicted[name][arm] = result
    row['models'] = predicted
    return row


def summarize(rows, weights):
    observed = dict(Counter(r['observed']['status'] for r in rows))
    summary = {'records': len(rows), 'observed': observed, 'models': {}}
    for name, arms in weights.items():
        summary['models'][name] = {}
        for arm in arms:
            cases = [r['models'][name][arm] for r in rows]
            dispositions = dict(Counter(r['status'] for r in cases))
            require(dispositions.get('paired', 0) + dispositions.get('observed_only', 0) ==
                    observed.get('crossed', 0), 'complete observed crossing denominator')
            match = [r for r in cases if r['status'] == 'paired']
            item = {'dispositions': dispositions, 'within_60_s': sum(r['timely'] for r in match)}
            for field in ('time_error_s', 'energy_error_Wh'):
                if match:
                    values = [r[field] for r in match]
                    item[field] = {'MAE': fsum(map(abs, values)) / len(match),
                                   'bias': fsum(values) / len(match)}
            summary['models'][name][arm] = item
    return summary


def audit(protocol, pin, study, fit, thermal, settings, identity, models, training):
    histories = read_holdout(protocol, thermal, identity, independent=True)
    reference_training = {trace_digest(record)
                          for batch in reopen(thermal, settings, identity, independent=True).values()
                          for record in batch}
    require(training == reference_training, 'independent historical channel decoding')
    with localcontext() as context:
        context.prec = 80
        tol = D(protocol['audit_abs_or_relative_tolerance'])
        weights = gains(protocol, fit, models, decimal=True)
        check(study['gains'], weights, tol, 'frozen mean gain')
        electrical = kernels(independent=True)
        checked = []
        for cell, history in histories.items():
            output = study['cells'][cell]
            require(output['member_sha256'] == history['member_sha256'] and
                    output['operation_types'] == history['operation_types'], 'same operations and source bytes')
            rows = []
            for source, saved in zip(history['rows'], output['records'], strict=True):
                require(len(source['t']) < 2 or source['trace_sha256'] not in training,
                        'train and held-out traces are distinct')
                expected = evaluate(source, weights, models, electrical, protocol, independent=True)
                check(saved, expected, tol, f'{cell} discharge {source["operation_index"]}')
                rows.append(expected)
            check(output['summary'], summarize(rows, weights), tol, cell)
            checked.extend(rows)
        check(study['summary'], summarize(checked, weights), tol, 'aggregate')
    return {'status': 'PASS', 'freeze_sha256': pin, 'independent_decimal_precision': 80,
            'checked_cells': len(histories), 'checked_discharges': len(checked),
            'checked_cutoff_roles': sum(len(arms) for arms in weights.values()) * len(checked),
            'previous_training_trace_hashes': len(training)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('capture', 'replay'))
    cli.add_argument('--freeze-sha256', required=True)
    args = cli.parse_args()
    path = HERE / 'freeze.json'
    pin = digest(path)
    require(pin == args.freeze_sha256, 'externally pinned study')
    freeze = load(path)
    for name, sha in freeze['files_sha256'].items():
        require(digest(HERE / name) == sha, f'unchanged source {name}')
    protocol = load(HERE / 'protocol.json')
    require(freeze['version'] == protocol['version'] and freeze['before_first_calculation'],
            'registered protocol and measurement freeze')
    capture = args.mode == 'capture'
    out = HERE / 'results'

    def retain(name, value):
        target, blob = out / f'{name}.json', encoded(value)
        if capture:
            with target.open('xb') as stream:
                stream.write(blob)
        else:
            require(target.read_bytes() == blob, f'identical retained {name}')

    if capture:
        out.mkdir()
        retain('first-attempt', {'freeze_sha256': pin, 'exclusive': True})
    fit, thermal, settings, identity, models = prior_inputs(protocol)
    training = {trace_digest(r) for batch in reopen(thermal, settings, identity).values() for r in batch}
    weights = gains(protocol, fit, models)
    electrical = kernels()
    cells = read_holdout(protocol, thermal, identity)
    rows = []
    for cell, history in cells.items():
        source = history.pop('rows')
        require(all(len(r['t']) < 2 or r['trace_sha256'] not in training for r in source),
                'held-out traces disjoint from all historical training records')
        history['records'] = [evaluate(r, weights, models, electrical, protocol) for r in source]
        history['summary'] = summarize(history['records'], weights)
        rows.extend(history['records'])
    result = {'status': 'PASS', 'freeze_sha256': pin, 'gains': weights, 'cells': cells,
              'summary': summarize(rows, weights), 'unique_previous_traces': len(training),
              'samples': sum(r['samples'] for r in rows)}
    retain('study', result)
    retain('audit', audit(protocol, pin, result, fit, thermal, settings, identity, models, training))
    print(json.dumps({'status': 'PASS', 'cells': len(cells), 'discharges': len(rows),
                      'scientific_sha256': {name: digest(out / f'{name}.json') for name in ('study', 'audit')}}))


if __name__ == '__main__':
    main()
