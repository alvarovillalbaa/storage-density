"""Immutable parent IO and distinct legacy source parsers; no new math here."""
from functools import lru_cache
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER / 'successors/passive-relaxation-v1'
VERSION = 'en02/relaxation-differences/1.0.0'


@lru_cache(maxsize=1)
def legacy():
    def module(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        obj = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(obj)
        return obj
    old_record = module('_difference_legacy_record', PARENT / 'record.py')
    previous = sys.modules.get('record')
    sys.modules['record'] = old_record
    try:
        old_audit = module('_difference_legacy_audit', PARENT / 'audit.py')
    finally:
        if previous is None:
            del sys.modules['record']
        else:
            sys.modules['record'] = previous
    return old_record, old_audit


sha = legacy()[0].sha
load = legacy()[0].load
pack = legacy()[0].pack
encoded = legacy()[0].encoded
digest = legacy()[0].digest
write = legacy()[0].write


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze')
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, value in mapping.items():
            p = base / name
            if Path(name).is_absolute() or '..' in Path(name).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p) != value:
                raise ValueError('frozen source/path:' + name)
    old_record, _ = legacy()
    old_record.source_pins()
    parent = load(PARENT / 'results/study.json')
    audit = load(PARENT / 'results/audit.json')
    assert parent['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == sha(PARENT / 'results/study.json')
    return load(HERE / 'protocol.json')
