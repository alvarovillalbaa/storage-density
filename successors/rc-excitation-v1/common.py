"""Pinned source access and strict I/O, with voltage labels removed at the boundary."""

import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/rc-excitation/1.0.0'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); sys.modules[name] = value; spec.loader.exec_module(value)
    return value


model = module('_excitation_frozen_monotone', HERE.parent / 'monotone-charge-v1/model.py')
data = module('_excitation_frozen_source', HERE.parent / 'nasa-voltage-model-v1/data.py')
decimal_model = module('_excitation_separate_decimal_features', HERE.parent / 'monotone-charge-v1/reference.py')


def load(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    def invalid(value): raise ValueError('nonfinite JSON: ' + value)
    return json.loads(Path(path).read_bytes(), object_pairs_hook=pairs, parse_constant=invalid)


def encoded(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(value): return hashlib.sha256(encoded(value)).hexdigest()


def write(path, value):
    raw = encoded(value)
    if len(raw) > load(HERE / 'protocol.json')['max_report_bytes']: raise ValueError('report budget exceeded')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open('xb') as stream: stream.write(raw)


def check_files(base, bindings):
    base = Path(base).resolve()
    for name, expected in bindings.items():
        path = base / name
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.resolve().is_relative_to(base): raise ValueError('unconfined bound path')
        if sha(path) != expected: raise ValueError('changed bound source: ' + name)


def checked(expected):
    if sha(HERE / 'freeze.json') != expected: raise ValueError('external freeze mismatch')
    check_files(HERE, load(HERE / 'freeze.json')['files_sha256'])
    check_files(OWNER, load(HERE / 'source-binding.json')['files_sha256'])
    return load(HERE / 'protocol.json')


def coefficients():
    return list(map(float, load(HERE.parent / 'monotone-charge-v1/results/fit.json')['models']['monotone_rc']['chosen']['coefficients']))


def cell_inputs(cell, settings, access):
    source = data.load_cell(cell, settings['cells'], access)
    assert len(source['records']) == settings['records_per_cell']
    assert sum(len(r['t']) for r in source['records']) == settings['source_samples_per_cell']
    records = []
    for record in source['records']:
        raw = ('\n'.join(float(t).hex() + ',' + float(i).hex() for t, i in zip(record['t'], record['i'])) + '\n').encode()
        records.append({key: record[key] for key in ('cell_id', 'operation_index', 'discharge_index', 't', 'i', 'voltage_time_sha256')})
        records[-1]['current_time_sha256'] = hashlib.sha256(raw).hexdigest()
    return records
