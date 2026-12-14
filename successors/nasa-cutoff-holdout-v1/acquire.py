"""Fetch and verify one bounded ZIP member from the public NASA archive."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile
import zlib

HERE = Path(__file__).resolve().parent
DIRECTORY = HERE.parent / 'nasa-discharge-intake-v1' / 'outer-directory.json'


def require(condition, description):
    if not condition:
        raise ValueError(description)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_range(config, start, size, prefix):
    end = start + size - 1
    path = prefix.with_suffix('.bin')
    raw_headers = prefix.with_suffix('.headers').read_text()
    response = raw_headers.strip().split('\n\n')[-1].splitlines()
    require(bool(re.fullmatch(r'HTTP/\S+ 206(?: .*)?', response[0])), 'HTTP 206 partial content')
    headers = {key.lower(): value.strip() for key, value in
               (line.split(':', 1) for line in response[1:])}
    require(headers.get('etag') == config['etag'], 'unchanged source ETag')
    require(headers.get('content-range') == f'bytes {start}-{end}/{config["outer_size"]}',
            'exact declared source range')
    require(path.stat().st_size == size, 'exact range byte length')
    return path.read_bytes()


def member_payload(config, entry, local_range, payload_range):
    local_offset = entry['local_offset']
    local = read_range(config, local_offset, 256, local_range)
    header = struct.unpack_from('<4s5H3I2H', local)
    signature, _, flags, method, _, _, crc, stored, unpacked, name_size, extra_size = header
    name = local[30:30 + name_size]
    require(signature == b'PK\x03\x04' and flags == entry['flags'] and method == entry['method'] == 8,
            'unmodified raw-deflate ZIP member')
    require(name.decode('ascii') == entry['name'] and crc == int(entry['CRC32'], 16) and
            stored == entry['compressed_bytes'] and unpacked == entry['uncompressed_bytes'],
            'local header agrees with pinned central directory')
    require(stored + 256 <= config['transfer_cap_bytes'] and unpacked <= config['transfer_cap_bytes'],
            'bounded transfer and inflation')
    offset = local_offset + 30 + name_size + extra_size
    compressed = read_range(config, offset, stored, payload_range)
    inflater = zlib.decompressobj(-15)
    raw = inflater.decompress(compressed, unpacked + 1)
    require(inflater.eof and not inflater.unconsumed_tail and not inflater.unused_data and
            len(raw) == unpacked and zlib.crc32(raw) == crc, 'complete CRC-checked nested ZIP')
    return raw, {'header_start': local_offset, 'header_bytes': 256, 'payload_start': offset,
                 'payload_bytes': stored, 'payload_sha256': digest(compressed),
                 'local_header_sha256': digest(local), 'verified_outer_member_crc32': f'{crc:08x}'}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('local_range', type=Path, help='prefix of the downloaded local ZIP header and HTTP headers')
    cli.add_argument('payload_range', type=Path, help='prefix of the downloaded deflate payload and HTTP headers')
    args = cli.parse_args()
    raw_protocol = (HERE / 'protocol.json').read_bytes()
    protocol = json.loads(raw_protocol)
    config = protocol['source']
    directory = DIRECTORY.read_bytes()
    require(digest(directory) == config['directory_sha256'], 'same source directory')
    known = protocol['source_groups'].values()
    excluded = {int(cell[1:]) for cells in known for cell in cells}
    candidates = []
    for item in json.loads(directory)['members']:
        label = re.search(r'BatteryAgingARC_((?:\d+_){3}\d+)\.zip$', item['name'])
        if label and excluded.isdisjoint(map(int, label[1].split('_'))):
            candidates.append(item)
    entry = min(candidates, key=lambda item: item['compressed_bytes'])
    require(entry['name'] == config['nested_name'], 'registered disjoint archive before data access')
    source = HERE / 'source'
    require(not source.exists(), 'first acquisition destination must be unused')
    raw, transfer = member_payload(config, entry, args.local_range, args.payload_range)
    with ZipFile(io.BytesIO(raw)) as archive:
        names = sorted(archive.namelist())
        expected = [cell + '.mat' for cell in config['cells']]
        roster = '_'.join(str(int(cell[1:])) for cell in config['cells'])
        readme = f'README_{roster}.txt'
        require(names == sorted([*expected, readme]), 'exact four MAT members plus source README')
        members = {name: {'bytes': archive.getinfo(name).file_size,
                         'crc32': f'{archive.getinfo(name).CRC:08x}'} for name in names}
        require(all(0 < item['bytes'] <= 4 * 1024**2 for item in members.values()),
                'bounded member sizes')
        documentation = archive.read(readme)
    source.mkdir()
    (source / 'selected-package.zip').write_bytes(raw)
    (source / 'SOURCE-README.txt').write_bytes(documentation)
    receipt = {'status': 'PASS', 'protocol_sha256': digest(raw_protocol),
               'directory_sha256': digest(directory), 'etag': config['etag'], 'transfer': transfer,
               'archive_sha256': digest(raw), 'archive_bytes': len(raw),
               'documentation_sha256': digest(documentation), 'members': members,
               'measurement_values_read': False,
               'pre_measurement_deviations': [
                   'Python child process curl returned exit code 6 on the 256-byte header. Direct curl returned validated HTTP ranges.',
                   'The first verifier expected README.txt. ZIP metadata showed README_49_50_51_52.txt; the verifier now requires the roster-specific name. No measurements had been decoded.'
               ]}
    (source / 'acquisition.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()
