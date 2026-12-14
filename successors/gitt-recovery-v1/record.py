"""Pin the original refusal and data-only decoder rather than editing them."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'gitt-step-v1'
PIN = '0d038f40cdf191c51f158c985c632b52256932aeabb033b3ae03997d2ba98e66'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def enc(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def load(path):
    def unique(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return json.loads(path.read_bytes(), object_pairs_hook=unique,
        parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def parents():
    assert sha(PARENT/'freeze.json') == PIN
    frozen = load(PARENT/'freeze.json')
    for n, h in frozen['files_sha256'].items():
        assert sha(PARENT/n) == h, n
    result = {}
    for name in ['data_only_npy', 'response']:
        spec = importlib.util.spec_from_file_location('_gitt_parent_'+name, PARENT/(name+'.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result[name] = module
    return result
