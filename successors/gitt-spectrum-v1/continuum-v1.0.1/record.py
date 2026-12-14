"""Five open-case all-rate correction,anchored to the immutable complete matrix."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
import importlib.util
s = importlib.util.spec_from_file_location('_gs_continuum_common', PARENT/'record.py')
common = importlib.util.module_from_spec(s)
s.loader.exec_module(common)
OWNER = common.OWNER
VERSION = 'en02/gitt-spectrum/continuum/1.0.1'
sha, pack, load, encoded, digest, write = common.sha, common.pack, common.load, common.encoded, common.digest, common.write
PINS = {'freeze.json': '0627b4be586fbf02944df9517d0a4ba3c1e57da6184551ccb4d9650739031b10',
        'results/study.json': 'da7853407ec6b516f4b29ce66ebae5a4abfd9692771bedd1aa4dd9e8e6deceea',
        'results/audit.json': '3194d5cc5cc923c04536dbfab5ac10add375c62ae8ba682ba733b246406ac35a'}

def parent():
    for n, h in PINS.items():
        assert sha(PARENT/n) == h, n
    common.checked(PINS['freeze.json'])
    d, a = load(PARENT/'results/study.json'), load(PARENT/'results/audit.json')
    assert d['status'] == a['status'] == 'PASS' and a['study_sha256'] == PINS['results/study.json']
    assert d['counts']['case_statuses'] == {'FINITE_POSITIVE_SPECTRUM_WITNESS': 185, 'UNRESOLVED_REALIZATION': 5}
    return d

def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, items in [(HERE, load(HERE/'freeze.json')['files_sha256']), (PARENT, load(HERE/'source-binding.json')['parent_files'])]:
        for n, h in items.items():
            q = Path(n)
            p = base/n
            assert not q.is_absolute() and '..' not in q.parts and not p.is_symlink() and p.resolve().is_relative_to(base)
            assert sha(p) == h, n
    parent()
    return load(HERE/'protocol.json')
