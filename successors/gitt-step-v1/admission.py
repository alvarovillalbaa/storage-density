"""Read retained source integrity and emit an explicit incomplete-cohort refusal."""
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

import data_only_npy as npy

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError('duplicate JSON key')
            result[k] = v
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def transport(headers, request, etag, total=16213529):
    status = re.findall(r'^HTTP/[^ ]+ (\d+)', headers, re.M)
    ranges = re.findall(r'^content-range:\s*(.+)$', headers, re.M | re.I)
    tags = re.findall(r'^etag:\s*(.+)$', headers, re.M | re.I)
    if (not status or status[-1] != '206' or not ranges or not tags
            or ranges[-1].strip() != f"bytes {request['start']}-{request['end']}/{total}"
            or tags[-1].strip() != etag):
        raise ValueError('HTTP range or object identity differs')


def inflate(raw, decoded_size, crc):
    if not 0 < decoded_size <= npy.MAX_BYTES:
        raise ValueError('decoded size budget')
    z = zlib.decompressobj(-15)
    decoded = z.decompress(raw, decoded_size + 1)
    if (len(decoded) != decoded_size or not z.eof or z.unused_data or z.unconsumed_tail
            or f'{zlib.crc32(decoded) & 0xffffffff:08x}' != crc):
        raise ValueError('DEFLATE size,terminal state or CRC differs')
    return decoded


def inspect(base=HERE):
    index = load(base / 'source/nmc-index.json')
    header_plan, body_plan = (load(base / f'nmc-iv-{phase}-plan.json') for phase in ('headers', 'bodies'))
    etag = index['object_ETag']
    if any(p['object_ETag'] != etag or p['complete_electrical_cohort_rest_minutes'] != [4, 8, 10, 16, 32]
            for p in (header_plan, body_plan)):
        raise ValueError('cohort or object binding differs')
    expected = {f'I-V_cycler_tr_{m}mins.npy' for m in (4, 8, 10, 16, 32)}
    if (set(r['member'] for r in body_plan['requests']) != expected
            or len(body_plan['requests']) != 5 or len(header_plan['requests']) != 5):
        raise ValueError('complete cohort request closure differs')
    members, numeric_rows = [], 0
    for body, request in zip(body_plan['requests'], header_plan['requests'], strict=True):
        row = next(r for r in index['members'] if r['member'] == body['member'])
        if request['member'] != body['member'] or row['method'] != 8 or row['flags'] & 1:
            raise ValueError('member schema differs')
        raw = (base / 'source' / request['id']).read_bytes()
        transport((base / 'source' / (request['id'] + '.headers')).read_text(), request, etag)
        if len(raw) != 256 or request['start'] != row['local_header_offset'] or request['end'] != request['start'] + 255:
            raise ValueError('local header range differs')
        values = struct.unpack_from('<4s5H3I2H', raw)
        size, extra = values[-2:]
        at = 30 + size + extra
        if (values[0] != b'PK\x03\x04' or values[2] != row['flags'] or values[3] != 8
                or at >= len(raw) or raw[30:30 + size].decode() != row['member']
                or body['start'] != request['start'] + at
                or body['end'] != body['start'] + row['compressed_bytes'] - 1
                or any(body[k] != row[k] for k in ('compressed_bytes', 'decoded_bytes', 'CRC32'))):
            raise ValueError('local ZIP and central-directory closure differs')
        z = zlib.decompressobj(-15)
        prefix = z.decompress(raw[at:], 8192)
        schema, _ = npy.header(prefix, complete=False)
        item = {'member': row['member'], 'partial_NPY_header': schema,
            'prefix_decoded_bytes': len(prefix), 'prefix_DEFLATE_end_reached': z.eof,
            'source_header_sha256': sha(raw), 'compressed_bytes_required': row['compressed_bytes'],
            'decoded_bytes_expected': row['decoded_bytes']}
        path = base / 'source' / body['id']
        if not path.exists():
            item.update(status='REFUSED_MISSING_COMPLETE_MEMBER', numeric_rows_decoded=0)
        else:
            compressed = path.read_bytes()
            transport((path.parent / (path.name + '.headers')).read_text(), body, etag)
            if len(compressed) != body['maximum_bytes']:
                raise ValueError('body length differs')
            decoded = inflate(compressed, row['decoded_bytes'], row['CRC32'])
            rows = npy.decode(decoded)
            numeric_rows += len(rows)
            item.update(status='COMPLETE_DATA_ONLY_DECODE', numeric_rows_decoded=len(rows),
                compressed_sha256=sha(compressed), decoded_sha256=sha(decoded))
        members.append(item)
    complete = sum(r['status'] == 'COMPLETE_DATA_ONLY_DECODE' for r in members)
    return {'status': 'COMPLETE_ELECTRICAL_COHORT' if complete == 5 else 'REFUSED_INCOMPLETE_ELECTRICAL_COHORT',
        'candidate_DOI': '10.17632/98thdkgp8z.1', 'expected_members': 5, 'complete_members': complete,
        'source_numeric_rows_decoded': numeric_rows, 'members': members,
        'complete_compressed_cohort_bytes_required': sum(r['compressed_bytes'] for r in body_plan['requests']),
        'whole_archive_publisher_SHA256_verified': False,
        'source_code_executed': False, 'physical_parameters_identified': False,
        'separate_thermal_members_acquired_or_used': False}
