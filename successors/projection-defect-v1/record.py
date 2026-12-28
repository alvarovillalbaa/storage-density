"""Strict bounded records and accepted finite-scale/reflection source pins."""
import importlib.util
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/projection-defect/1.0.0'
spec = importlib.util.spec_from_file_location('_projection_defect_old_io', HERE.parent/'finite-scale-v1/record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha, pack, encoded, digest, decode, load = [getattr(old, k) for k in ['sha', 'pack', 'encoded', 'digest', 'decode', 'load']]
PINS = {
    'finite-scale-v1': {
        'freeze.json': 'd90674d1bbc4949a66ba40270582a9c13328e63738d194feb89108cf9e27ea0c',
        'protocol.json': 'ea0343115edc140bb67e012bc32e8f604a22f95738bab26289f4d7de96b88279',
        'results/study.json': 'bdb171d8bfee782c0d0393bbe34b16ef91ecc5e9031d9446bcda2b760f51b9df',
        'results/audit.json': 'bf0e0876fdf4542c2f15c83c8246cfd2a2776767edf224bfbffdae4c133b31d2'},
    'reflection-minimum-v1': {
        'freeze.json': 'd53b32f343a364108c9152136477d79e67ecd38588f259809fc0da06a2f05341',
        'protocol.json': 'df07155ac43a950d1a2a20c92b84d0b839a1336fc0e9ad2bc7789ead55e3b011',
        'results/study.json': '8248a1545a1ba0c8c3594c591a42a6475d5f31dbe428ce7a0af079122af7a918',
        'results/audit.json': 'df8e59f020b3b3d206524c92021d1487d5fc70a9558feeaff21cab8464726b37'}}


def module(name, path):
    return old.module(name, path)


def child(base, name):
    path = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base):
        raise ValueError('confined source path')
    return path


def write(path, obj):
    raw = encoded(obj)
    if len(raw) > 8388608:
        raise ValueError('8MiB canonical record cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, value in mapping.items():
            if sha(child(base, name)) != value:
                raise ValueError('bound source:'+name)
    p = load(HERE/'protocol.json')
    if p['version'] != VERSION or p['cohort'] != {'finite_profiles': 48, 'legacy_period_controls': 19, 'period_jobs': 67, 'infinite_limits': 12, 'legacy_no_orbit_cards': 23}:
        raise ValueError('whole registered source cohort')
    return p


def parents():
    reports = []
    for stage, pins in PINS.items():
        base = OWNER/'successors'/stage
        for name, pin in pins.items():
            if sha(child(base, name)) != pin:
                raise ValueError('accepted source identity:'+stage+'/'+name)
        s, a = [load(base/n) for n in ['results/study.json', 'results/audit.json']]
        if s['status'] != a['status'] or s['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or a['counts'] != s['counts']:
            raise ValueError('accepted source receipt')
        reports.append(s)
    scale, reflection = reports
    if len(scale['jobs']) != 67 or len(scale['finite_roles']) != 60 or len(scale['legacy_roles']) != 42 or len(reflection['stationary_cards']) != 42:
        raise ValueError('complete old source matrix')
    return scale, reflection


def counts(roles, limits, absent):
    return {'period_jobs': len(roles), 'finite_profiles': sum(r['source_kind'] == 'finite' for r in roles),
        'legacy_period_controls': sum(r['source_kind'] == 'legacy' for r in roles), 'infinite_limits': len(limits),
        'legacy_no_orbit_cards': len(absent), 'statuses': dict(Counter(r['status'] for r in roles)),
        'positive_projection_deficit_brackets': sum(r['status'] == 'POSITIVE_PROJECTION_DEFICIT_GLOBAL_GAP_BOUNDED' for r in roles)}
