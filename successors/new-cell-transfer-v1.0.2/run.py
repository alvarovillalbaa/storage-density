"""Versioned exact documentary-name adapter;frozen numeric entrypoints unchanged."""
import argparse
import io
from pathlib import Path, PurePosixPath
import sys
import zipfile

HERE = Path(__file__).resolve().parent; PARENT = HERE.parent/'new-cell-transfer-v1'; TRANSPORT = HERE.parent/'new-cell-curl-transport-v1.0.1'; OWNER = HERE.parents[1]
sys.path.insert(0, str(PARENT)); import study as science
VERSION = 'en02/new-cell-transfer-source-boundary/1.0.2'


def inspect_package(raw, cells, maximum_member):
    names = {'README_45_46_47_48.txt'}|{cell+'.mat' for cell in cells}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if len(entries) != len(names) or {i.filename for i in entries} != names: raise ValueError('exact corrected source member set')
        members = {}; document = None
        for info in entries:
            path = PurePosixPath(info.filename)
            if path.is_absolute() or '..' in path.parts or info.flag_bits&1 or info.is_dir(): raise ValueError('unsafe corrected source member')
            if info.filename == 'README_45_46_47_48.txt':
                if info.file_size > 65536: raise ValueError('source document cap')
                document = archive.read(info)
            else:
                if info.file_size > maximum_member: raise ValueError('unchanged MAT member cap')
                members[path.stem] = {'member': info.filename, 'bytes': info.file_size, 'CRC32': format(info.CRC, '08x')}
        if document is None or set(members) != set(cells): raise ValueError('complete corrected documentary source gate')
        return members, document


def checked(pin):
    if science.sha(HERE/'freeze.json') != pin: raise ValueError('external corrected boundary freeze')
    for base, files in ((HERE, science.load(HERE/'freeze.json')['files_sha256']), (OWNER, science.load(HERE/'source-binding.json')['owner_files'])):
        for name, digest in files.items():
            path = base/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or science.sha(path) != digest: raise ValueError('corrected boundary/parent drift:'+name)
    return science.checked(science.load(HERE/'protocol.json')['parent_registration_sha256'])


def install_adapter(pin):
    checked(pin); old_header = science.header
    science.acquire.inspect_package = inspect_package
    science.header = lambda registration: {**old_header(registration), 'source_boundary_version': VERSION, 'source_boundary_freeze_sha256': pin}


def admit(pin):
    p = checked(pin); install_adapter(pin)
    if (PARENT/'source').exists() or (PARENT/'source-admission.json').exists(): raise ValueError('preserve source admission')
    header = (TRANSPORT/'results/local-header.bin').read_bytes(); compressed = (TRANSPORT/'results/compressed-failed-body.bin').read_bytes()
    plan = science.load(TRANSPORT/'results/compressed-plan.json'); calls = []
    def requester(url, start, end, etag, total):
        index = len(calls); expected = (p['selected_local_header_offset'], p['selected_local_header_offset']+255) if index == 0 else (plan['start'], plan['end'])
        if index > 1 or (start, end) != expected or url != p['source_archive_URL'] or etag != p['source_ETag_from_prior_index'] or total != p['source_archive_bytes_from_prior_index']: raise ValueError('original exact range identity')
        calls.append(expected); return header if index == 0 else compressed
    raw, readme, meta = science.acquire.fetch_package(p, requester=requester)
    if len(calls) != 2: raise ValueError('original two source ranges required')
    directory = PARENT/'source'; directory.mkdir()
    for name, data in [('selected-package.zip', raw), ('SOURCE-README.txt', readme)]:
        with (directory/name).open('xb') as stream: stream.write(data)
    registration = science.load(HERE/'protocol.json')['parent_registration_sha256']
    admission = {**science.header(registration), 'status': 'SOURCE_BYTES_ADMITTED_NOT_SCIENTIFICALLY_DECODED',
                 'files': {str(path.relative_to(PARENT)): {'sha256': science.sha(path), 'bytes': path.stat().st_size} for path in directory.iterdir()}, **meta,
                 'transport_freeze_sha256': science.load(HERE/'protocol.json')['transport_freeze_sha256'],
                 'inherited_compressed_body_sha256': science.sha(TRANSPORT/'results/compressed-failed-body.bin'), 'additional_network_GETs': 0,
                 'documentary_member': 'README_45_46_47_48.txt'}
    science.validate_admission(admission, p, raw, readme, registration); science.exclusive(PARENT/'source-admission.json', admission)
    science.exclusive(HERE/'source-context.json', {'status': 'SOURCE_CONTEXT_RECORDED_BEFORE_NUMERIC_DECODE',
        'source_admission_sha256': science.sha(PARENT/'source-admission.json'), 'README_sha256': science.sha(directory/'SOURCE-README.txt'),
        'context': science.load(HERE/'protocol.json')['pre_numeric_context'], 'source_documentary_member': admission['documentary_member'],
        'numeric_values_decoded': False, 'additional_network_GETs': 0})
    print({'status': 'PASS', 'source_admission_sha256': science.sha(PARENT/'source-admission.json'), 'numeric_values_decoded': False})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False); parser.add_argument('--source-boundary-freeze-sha256', required=True); args, rest = parser.parse_known_args()
    if rest == ['admit']: admit(args.source_boundary_freeze_sha256)
    else:
        install_adapter(args.source_boundary_freeze_sha256)
        context = science.load(HERE/'source-context.json')
        if context['status'] != 'SOURCE_CONTEXT_RECORDED_BEFORE_NUMERIC_DECODE' or context['source_admission_sha256'] != science.sha(PARENT/'source-admission.json') or context['context'] != science.load(HERE/'protocol.json')['pre_numeric_context'] or context['README_sha256'] != science.sha(PARENT/'source/SOURCE-README.txt') or context['numeric_values_decoded'] is not False: raise ValueError('source applicability must be recorded before capture')
        sys.argv = [str(PARENT/'study.py')]+rest; science.main()
