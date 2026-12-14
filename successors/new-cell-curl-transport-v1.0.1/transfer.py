"""Offline range planning/terminal recording;no subprocess or network calls."""
import argparse
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
import shlex
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent; SCIENCE = HERE.parent/'new-cell-transfer-v1'; OWNER = HERE.parents[1]
sys.path.insert(0, str(SCIENCE)); import study as science


def checked(pin):
    if science.sha(HERE/'freeze.json') != pin: raise ValueError('external transport freeze')
    for base, files in ((HERE, science.load(HERE/'freeze.json')['files_sha256']), (OWNER, science.load(HERE/'source-binding.json')['owner_files'])):
        for name, digest in files.items():
            path = base/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or science.sha(path) != digest: raise ValueError('transport/parent drift or path escape:'+name)
    protocol = science.load(HERE/'protocol.json'); return science.checked(protocol['scientific_registration_sha256'])


def headers(raw):
    code = None; selected = {}
    for line in raw.decode('iso-8859-1').splitlines():
        if line.startswith('HTTP/'):
            code = int(line.split()[1]); selected = {}
        elif ':' in line:
            key, value = line.split(':', 1)
            if key.lower() in ('etag', 'content-range', 'content-length', 'content-type', 'date', 'last-modified'): selected[key.lower()] = value.strip()
    return code, selected


def valid_range(code, selected, raw, start, end, p, returncode):
    expected = end-start+1
    if returncode != 0 or code != 206 or selected.get('etag') != p['source_ETag_from_prior_index'] or selected.get('content-range') != f"bytes {start}-{end}/{p['source_archive_bytes_from_prior_index']}" or len(raw) != expected:
        raise ValueError('exact source range/object/terminal gate')
    if 'content-length' in selected and selected['content-length'] != str(expected): raise ValueError('source content length')


def local_header(raw, p):
    values = struct.unpack_from('<4s5H3I2H', raw); signature, version, flags, method, _, _, _, _, _, nl, el = values
    if signature != b'PK\x03\x04' or method != 8 or flags&1 or version > 63 or 30+nl+el > 256 or raw[30:30+nl].decode('utf-8') != p['selected_outer_member']: raise ValueError('original local header/member gate')
    return p['selected_local_header_offset']+30+nl+el


def cleanup(paths, folder):
    for path in paths:
        if path.exists(): path.unlink()
    folder.rmdir()


def command(p, folder, role, start, end):
    path = Path(folder)/role
    return ['curl', '-LsS', '--max-redirs', '0', '--retry', '0', '--connect-timeout', '10', '--max-time', '60', '--max-filesize', str(end-start+1),
            '--proto', '=https', '--proto-redir', '=https', '--header', f'Range: bytes={start}-{end}', '--header', 'If-Match: '+p['source_ETag_from_prior_index'],
            '--dump-header', str(path)+'.headers', '--output', str(path)+'.body', '--stderr', str(path)+'.stderr', p['source_archive_URL']]


def emit(args): print(shlex.join(args).replace('=https', "'=https'"), flush=True)


def prepare(pin):
    p = checked(pin)
    if (HERE/'results').exists() or (SCIENCE/'source').exists() or (SCIENCE/'source-admission.json').exists(): raise ValueError('preserve original source/transport attempt')
    folder = Path(tempfile.mkdtemp(prefix='en02-new-cell-', dir='/private/tmp')); start = p['selected_local_header_offset']
    args = command(p, folder, 'header', start, start+255)
    science.exclusive(HERE/'results/plan.json', {'transport_freeze_sha256': pin, 'temporary_folder': str(folder), 'header_command': args})
    emit(args)


def read_terminal(pin, role, returncode, start, end, p):
    plan = science.load(HERE/'results/plan.json'); folder = Path(plan['temporary_folder']); prefix = folder/role
    hp, bp, ep = (Path(str(prefix)+suffix) for suffix in ('.headers', '.body', '.stderr'))
    code, selected = headers(hp.read_bytes() if hp.exists() else b''); raw = bp.read_bytes() if bp.exists() else b''
    result = {'role': role, 'transport_freeze_sha256': pin, 'curl_returncode': returncode, 'http_status': code, 'selected_headers': selected,
              'bytes': len(raw), 'body_sha256': __import__('hashlib').sha256(raw).hexdigest(), 'recorded_at': datetime.now(timezone.utc).isoformat()}
    try: valid_range(code, selected, raw, start, end, p, returncode)
    except ValueError as exc:
        result.update(status='RETAINED_RANGE_REFUSAL', reason=str(exc), stderr=ep.read_text()[:4096] if ep.exists() else '')
        science.exclusive(HERE/('results/'+role+'-terminal.json'), result)
        if raw:
            with (HERE/('results/'+role+'-failed-body.bin')).open('xb') as stream: stream.write(raw)
        cleanup((hp, bp, ep), folder)
        raise
    result['status'] = 'PASS'; science.exclusive(HERE/('results/'+role+'-terminal.json'), result)
    return raw, folder, (hp, bp, ep)


def record_header(pin, returncode):
    p = checked(pin); start = p['selected_local_header_offset']; raw, folder, paths = read_terminal(pin, 'header', returncode, start, start+255, p)
    path = HERE/'results/local-header.bin'
    with path.open('xb') as stream: stream.write(raw)
    try: start = local_header(raw, p)
    except Exception as exc:
        science.exclusive(HERE/'results/header-admission-refusal.json', {'status': 'RETAINED_HEADER_REFUSAL', 'reason': type(exc).__name__+':'+str(exc), 'numeric_values_decoded': False})
        cleanup(paths, folder); raise
    end = start+p['selected_compressed_bytes']-1; args = command(p, folder, 'compressed', start, end)
    science.exclusive(HERE/'results/compressed-plan.json', {'start': start, 'end': end, 'command': args, 'local_header_sha256': science.sha(path)})
    for path in paths:
        if path.exists(): path.unlink()
    emit(args)


def admit(pin, returncode):
    p = checked(pin); plan = science.load(HERE/'results/compressed-plan.json'); compressed, folder, paths = read_terminal(pin, 'compressed', returncode, plan['start'], plan['end'], p)
    header = (HERE/'results/local-header.bin').read_bytes(); calls = []
    def requester(url, start, end, etag, total):
        index = len(calls); expected = (p['selected_local_header_offset'], p['selected_local_header_offset']+255) if index == 0 else (plan['start'], plan['end'])
        if index > 1 or (start, end) != expected or url != p['source_archive_URL'] or etag != p['source_ETag_from_prior_index'] or total != p['source_archive_bytes_from_prior_index']: raise ValueError('frozen reader exact replay request')
        calls.append(expected); return header if index == 0 else compressed
    try: raw, readme, meta = science.acquire.fetch_package(p, requester=requester)
    except Exception as exc:
        with (HERE/'results/compressed-failed-body.bin').open('xb') as stream: stream.write(compressed)
        science.exclusive(HERE/'results/package-admission-refusal.json', {'status': 'RETAINED_PACKAGE_REFUSAL', 'reason': type(exc).__name__+':'+str(exc), 'numeric_values_decoded': False})
        cleanup(paths, folder); raise
    if len(calls) != 2: raise ValueError('both source ranges required')
    directory = SCIENCE/'source'; directory.mkdir()
    for name, data in [('selected-package.zip', raw), ('SOURCE-README.txt', readme)]:
        with (directory/name).open('xb') as stream: stream.write(data)
    registration = science.load(HERE/'protocol.json')['scientific_registration_sha256']
    admission = {**science.header(registration), 'status': 'SOURCE_BYTES_ADMITTED_NOT_SCIENTIFICALLY_DECODED',
                 'files': {str(path.relative_to(SCIENCE)): {'sha256': science.sha(path), 'bytes': path.stat().st_size} for path in directory.iterdir()},
                 **meta, 'transport_freeze_sha256': pin, 'direct_managed_curl': True}
    science.validate_admission(admission, p, raw, readme, registration); science.exclusive(SCIENCE/'source-admission.json', admission)
    cleanup(paths, folder)
    science.exclusive(HERE/'results/acquisition.json', {'status': 'PASS', 'transport_freeze_sha256': pin, 'source_admission_sha256': science.sha(SCIENCE/'source-admission.json'),
                      'data_GETs': 2, 'transferred_bytes': len(header)+len(compressed), 'retained_raw_bytes': len(raw)+len(readme),
                      'temporary_directory_removed': True, 'automatic_retries': 0, 'numeric_values_decoded': False})
    print({'status': 'PASS', 'source_admission_sha256': science.sha(SCIENCE/'source-admission.json'), 'raw_bytes': len(raw), 'numeric_values_decoded': False})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'record-header', 'admit')); parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--returncode', type=int); a = parser.parse_args()
    if a.mode == 'prepare': prepare(a.freeze_sha256)
    elif a.mode == 'record-header': record_header(a.freeze_sha256, a.returncode)
    else: admit(a.freeze_sha256, a.returncode)
