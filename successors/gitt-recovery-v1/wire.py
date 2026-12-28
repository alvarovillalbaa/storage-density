"""Full-cohort member checks and pinned data-only decoding; no arbitrary loads."""
import hashlib
import struct
import zlib
import record


def inflate(raw, decoded_size, crc):
    assert 0 < decoded_size <= 16777216
    z = zlib.decompressobj(-15)
    decoded = z.decompress(raw, decoded_size+1)
    assert len(decoded) == decoded_size and z.eof and not z.unused_data and not z.unconsumed_tail
    assert f'{zlib.crc32(decoded)&0xffffffff:08x}' == crc
    return decoded


def read_cohort():
    modules = record.parents()
    decoder = modules['data_only_npy']
    plan = record.load(record.HERE/'acquisition-plan.json')
    old = record.load(record.PARENT/'nmc-iv-bodies-plan.json')
    assert plan['requests'] == old['requests'] and plan['object_ETag'] == old['object_ETag']
    captures = record.load(record.HERE/'acquisition.json')['records']
    assert [r['request'] for r in captures] == plan['requests'] and len(captures) == 5
    index = record.load(record.PARENT/'source/nmc-index.json')
    header_plan = record.load(record.PARENT/'nmc-iv-headers-plan.json')['requests']
    # Complete integrity/header gate before any numeric source decoder runs.
    for r, c, h in zip(plan['requests'], captures, header_plan, strict=True):
        headers = c['selected_headers']
        assert c['returncode'] == 0 and c['HTTP_status_chain'][-1] == 206
        assert headers['etag'] == plan['object_ETag'] and headers['content-range'] == f"bytes {r['start']}-{r['end']}/16213529"
        raw = (record.HERE/'source'/(r['id']+'.deflate')).read_bytes()
        assert len(raw) == r['compressed_bytes'] == r['maximum_bytes'] == int(headers['content-length'])
        entry = next(x for x in index['members'] if x['member'] == r['member'])
        local = (record.PARENT/'source'/h['id']).read_bytes()
        fields = struct.unpack_from('<4s5H3I2H', local)
        size, extra = fields[-2:]
        assert fields[0] == b'PK\x03\x04' and fields[3] == 8 and not fields[2]&1
        assert local[30:30+size].decode() == r['member'] == h['member']
        assert r['start'] == entry['local_header_offset']+30+size+extra and r['end'] == r['start']+entry['compressed_bytes']-1
        assert all(r[k] == entry[k] for k in ['CRC32', 'compressed_bytes', 'decoded_bytes'])
        decoded = inflate(raw, r['decoded_bytes'], r['CRC32'])
        decoder.header(decoded)
    all_rows, members = [], []
    expected = record.load(record.HERE/'protocol.json')['expected_rows']
    for r, n in zip(plan['requests'], expected, strict=True):
        path = record.HERE/'source'/(r['id']+'.deflate')
        raw = path.read_bytes()
        decoded = inflate(raw, r['decoded_bytes'], r['CRC32'])
        rows = decoder.decode(decoded)
        assert len(rows) == n
        all_rows.append(rows)
        members.append({'rest_label_minutes': r['rest_label_minutes'], 'member': r['member'], 'rows': n,
            'compressed_bytes': len(raw), 'decoded_bytes': len(decoded), 'CRC32': r['CRC32'],
            'compressed_sha256': record.sha(path), 'decoded_sha256': hashlib.sha256(decoded).hexdigest()})
    assert sum(map(len, all_rows)) == 176320
    return all_rows, members, modules['response']
