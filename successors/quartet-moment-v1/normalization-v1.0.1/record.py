"""Versioned exact-unit correction; inherited science and failed freeze retained."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
OWNER = PARENT.parents[1]
VERSION = 'en02/quartet-moment/1.0.1'
ORIGINAL_FREEZE = '2a8df9d0cc4ff957952de06d7569c719b113884f53eedd72c7337d83f4496047'
spec = importlib.util.spec_from_file_location('_qm_original_record', PARENT / 'record.py')
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
sha, pack, encoded, load, write = original.sha, original.pack, original.encoded, original.load, original.write
sources, shape = original.sources, original.shape


def checked(pin):
    original.checked(ORIGINAL_FREEZE)
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external normalization freeze')
    for name, h in load(HERE / 'freeze.json')['files_sha256'].items():
        p = HERE / name
        if Path(name).is_absolute() or '..' in Path(name).parts or p.is_symlink() or not p.resolve().is_relative_to(HERE) or sha(p) != h:
            raise ValueError('normalization source/path:' + name)
    return load(HERE / 'protocol.json')
