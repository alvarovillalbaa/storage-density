"""One bounded public source request;no source code or numeric pickle executes."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')


def archive_gate(path, plan):
    old = json.loads((OWNER/plan['retained_source_index']).read_bytes())
    assert old['archive_metadata']['publisher_whole_archive_sha256_not_yet_verified'] == plan['retained_publisher_sha256']
    assert old['archive_metadata']['archive_bytes'] == path.stat().st_size == plan['expected_body_bytes']
    assert sha(path) == plan['retained_publisher_sha256']
    spec = importlib.util.spec_from_file_location('_gitt_thermal_header', OWNER/'successors/gitt-step-v1/data_only_npy.py')
    decoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(decoder)
    entries = []
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        assert [x.filename for x in infos] == [x['member'] for x in old['members']]
        assert len({x.filename for x in infos}) == len(infos) == 12
        assert sum(x.file_size for x in infos) <= plan['maximum_total_decoded_bytes']
        for item, original in zip(infos, old['members']):
            assert not item.flag_bits&1 and item.compress_type == 8
            assert (item.header_offset, item.flag_bits, item.compress_size, item.file_size, f'{item.CRC:08x}') == (
                original['local_header_offset'], original['flags'], original['compressed_bytes'], original['decoded_bytes'], original['CRC32'])
            assert item.file_size <= plan['maximum_decoded_member_bytes']
            with archive.open(item) as stream:
                body = stream.read(plan['maximum_decoded_member_bytes']+1)
            assert len(body) == item.file_size and f'{zlib.crc32(body)&0xffffffff:08x}' == original['CRC32']
            row = {'member': item.filename, 'decoded_bytes': len(body), 'decoded_sha256': hashlib.sha256(body).hexdigest(),
                   'CRC32': original['CRC32'], 'compressed_bytes': item.compress_size, 'local_header_offset': item.header_offset}
            if item.filename.endswith('.npy'):
                header, offset = decoder.header(body)
                row.update(NPY_shape=list(header['shape']), NPY_data_offset=offset, numeric_rows_decoded=0)
            entries.append(row)
    return {'status': 'PASS', 'whole_archive_matches_retained_publisher_SHA256': True, 'entries': entries,
            'numeric_rows_decoded': 0, 'physical_authentication_or_calibration': False}


def main():
    plan = json.loads((HERE/'acquisition-plan.json').read_bytes())
    raw = HERE/plan['raw_path']
    assert not raw.exists() and not (HERE/'acquisition.json').exists()
    raw.parent.mkdir(parents=True, exist_ok=True)
    args = ['curl', '--http1.1', '--location', '--proto', '=https', '--proto-redir', '=https', '--max-redirs', '3',
            '--max-time', '45', '--connect-timeout', '10', '--retry', '0', '--silent', '--show-error',
            '--max-filesize', str(plan['expected_body_bytes']), '--header', 'If-Match: '+plan['object_ETag'],
            '--dump-header', '-', '--output', str(raw), plan['url']]
    proc = subprocess.run(args, capture_output=True, timeout=55)
    headers = proc.stdout.decode('iso-8859-1')
    statuses = [int(x) for x in re.findall(r'^HTTP/\S+\s+(\d{3})', headers, re.M)]
    blocks = re.split(r'\r?\n\r?\n', headers)
    selected = {}
    for block in blocks:
        if re.match(r'^HTTP/', block):
            selected = {}
            for line in block.splitlines()[1:]:
                if ':' in line:
                    name, value = line.split(':', 1)
                    if name.lower() in ['etag', 'content-length', 'content-type', 'last-modified']:
                        selected[name.lower()] = value.strip()
    error = proc.stderr.decode(errors='replace')
    error = re.sub(r'https?://[^\s]+', '[URL omitted]', error)
    length, digest = (raw.stat().st_size, sha(raw)) if raw.exists() else (0, None)
    admitted = proc.returncode == 0 and statuses and statuses[-1] == 200 and length == plan['expected_body_bytes'] and digest == plan['retained_publisher_sha256'] and selected.get('etag') == plan['object_ETag']
    result = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'status': 'PASS' if admitted else 'REFUSED',
              'url': plan['url'], 'curl_returncode': proc.returncode, 'HTTP_status_chain': statuses, 'selected_headers': selected,
              'raw_path': plan['raw_path'], 'body_bytes': length, 'body_sha256': digest, 'stderr': error,
              'signed_redirect_queries_or_cookies_retained': False, 'retries': 0,
              'source_code_execution': False, 'new_measurements': 0}
    if admitted:
        try:
            result['archive_gate'] = archive_gate(raw, plan)
        except (ValueError, AssertionError, zipfile.BadZipFile, OSError) as exc:
            result['status'] = 'REFUSED'
            result['archive_gate_failure'] = type(exc).__name__+':'+str(exc)
    write(HERE/'acquisition.json', result)
    print(json.dumps({'status': result['status'], 'curl_returncode': proc.returncode, 'HTTP_status_chain': statuses,
                      'body_bytes': length, 'body_sha256': digest,
                      'whole_archive_SHA256_verified': result.get('archive_gate', {}).get('whole_archive_matches_retained_publisher_SHA256', False)}))
    if result['status'] != 'PASS':
        raise SystemExit(2)


if __name__ == '__main__':
    main()
