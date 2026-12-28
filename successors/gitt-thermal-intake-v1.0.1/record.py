"""Strict records, deterministic bounded tapes and explicit source pins."""
from contextlib import contextmanager
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = OWNER/'successors/gitt-thermal-intake-v1'
VERSION = 'en02/gitt-thermal-intake/1.0.1'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    def unique(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError('duplicate JSON key')
            out[key] = value
        return out
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique,
                      parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, value):
    raw = encoded(value)
    assert len(raw) <= 8388608
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def compress(raw):
    assert len(raw) <= 41943040
    stream = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=stream, compresslevel=9, mtime=0) as target:
        target.write(raw)
    value = stream.getvalue()
    assert len(value) <= 8388608
    return value


def tape(path):
    assert path.stat().st_size <= 8388608
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(41943041)
    assert len(raw) <= 41943040 and compress(raw) == path.read_bytes()
    return raw


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@contextmanager
def aliases(values):
    old = {k: sys.modules.get(k) for k in values}
    sys.modules.update(values)
    try:
        yield
    finally:
        for key, value in old.items():
            if value is None:
                sys.modules.pop(key, None)
            else:
                sys.modules[key] = value


def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, bindings in [(HERE, load(HERE/'freeze.json')['files_sha256']),
                           (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, digest in bindings.items():
            path = base/name
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            assert not path.is_symlink() and path.resolve().is_relative_to(base)
            assert sha(path) == digest, name
    return load(HERE/'protocol.json')
