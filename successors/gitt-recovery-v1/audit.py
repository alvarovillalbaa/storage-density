"""Shared frozen data decoder, separate index selection and Decimal pair audit."""
import csv
from decimal import Decimal as D, localcontext
import gzip
import hashlib
import io
import json
import sys
import zlib
import record


def close(actual, expected):
    with localcontext() as c:
        c.prec = 80
        value = D.from_float(actual) if type(actual) is float else D(actual)
        assert abs(value-expected) <= D('1e-12')*(1+abs(expected))


def verify(report):
    p = record.load(record.HERE/'protocol.json')
    frozen = record.load(record.HERE/'freeze.json')
    for n, h in frozen['files_sha256'].items():
        assert record.sha(record.HERE/n) == h, n
    assert report['status'] == 'PASS' and report['version'] == p['version'] and report['protocol_sha256'] == record.sha(record.HERE/'protocol.json')
    assert report['limits'] == p['limits'] and report['unit_roles'] == p['units']
    assert report['source_admission'] == 'COMPLETE_ELECTRICAL_COHORT' and report['parent_preparation_freeze_sha256'] == record.PIN
    assert report['sampling_and_decoder_parent_code_reused_unchanged'] is True
    assert all(report[k] is False for k in ['source_code_executed', 'arbitrary_unpickling', 'whole_archive_publisher_SHA256_verified',
        'physical_parameters_identified', 'physical_validation', 'native_admission', 'fit_performed'])
    raw = (record.HERE/'results/source-rows.csv.gz').read_bytes()
    text = gzip.decompress(raw)
    assert hashlib.sha256(raw).hexdigest() == report['source_hex_CSV_gzip_sha256']
    assert hashlib.sha256(text).hexdigest() == report['source_hex_CSV_sha256']
    reader = csv.DictReader(io.StringIO(text.decode(), newline=''))
    assert reader.fieldnames == ['rest_label_minutes', 'source_row', 'time_s_hex', 'current_A_hex', 'voltage_V_hex']
    tables = {m: [] for m in p['cohort_minutes']}
    for r in reader:
        m, i = int(r['rest_label_minutes']), int(r['source_row'])
        assert i == len(tables[m])
        tables[m].append(tuple(float.fromhex(r[n]) for n in ['time_s_hex', 'current_A_hex', 'voltage_V_hex']))
    decoder = record.parents()['data_only_npy']
    plan = record.load(record.HERE/'acquisition-plan.json')
    assert len(report['traces']) == len(plan['requests']) == 5
    expected_windows = []
    total = clock_refusals = 0
    with localcontext() as context:
        context.prec = 80
        for request, trace in zip(plan['requests'], report['traces'], strict=True):
            m = request['rest_label_minutes']
            compressed = (record.HERE/'source'/(request['id']+'.deflate')).read_bytes()
            decoded = zlib.decompress(compressed, -15)
            assert len(compressed) == request['compressed_bytes'] and len(decoded) == request['decoded_bytes']
            assert f'{zlib.crc32(decoded)&0xffffffff:08x}' == request['CRC32'] == trace['CRC32']
            assert hashlib.sha256(compressed).hexdigest() == trace['compressed_sha256']
            assert hashlib.sha256(decoded).hexdigest() == trace['decoded_sha256']
            # The binary decoder is explicitly shared; source-byte independence is not claimed.
            rows = decoder.decode(decoded)
            assert rows == tables[m] and len(rows) == trace['rows'] == trace['source_samples']
            total += len(rows)
            assert trace['rest_label_minutes'] == m and trace['member'] == request['member']
            assert (trace['compressed_bytes'], trace['decoded_bytes']) == (len(compressed), len(decoded))
            tape = hashlib.sha256()
            for i, row in enumerate(rows):
                tape.update(record.enc([i, *[v.hex() for v in row]]))
            assert tape.hexdigest() == trace['source_binary64_hex_tape_sha256']
            assert [min(r[1] for r in rows), max(r[1] for r in rows)] == trace['current_range_A']
            assert [min(r[2] for r in rows), max(r[2] for r in rows)] == trace['voltage_range_V']
            assert (trace['first_time_s'], trace['last_time_s']) == (rows[0][0], rows[-1][0])
            classes = [2 if abs(r[1]) >= .5 else 0 if abs(r[1]) <= .01 else 1 for r in rows]
            reversals = sum(rows[i][0] < rows[i-1][0] for i in range(1, len(rows)))
            assert trace['clock_reversals'] == reversals and trace['equal_time_steps'] == sum(rows[i][0] == rows[i-1][0] for i in range(1, len(rows)))
            assert trace['sample_classes'] == {'ACTIVE': classes.count(2), 'REST': classes.count(0), 'BAND': classes.count(1)}
            if reversals:
                assert trace['status'] == 'REFUSED_CLOCK_REVERSAL' and trace['window_slots'] == 0
                clock_refusals += 1
                continue
            assert trace['status'] == 'RECORDED_PAIRS_ONLY'
            runs = []
            for i, cls in enumerate(classes):
                if cls == 0 and (i == 0 or classes[i-1] != 0):
                    runs.append([i, i])
                elif cls == 0:
                    runs[-1][1] = i
            count_before = len(expected_windows)
            prior_end = -1
            for start, end in runs:
                active = [j for j in range(prior_end+1, start) if classes[j] == 2]
                before = active[-1] if active else None
                for offset in [0, 1, 10, 60]:
                    w = {'rest_label_minutes': m, 'first_rest_index': start, 'last_rest_index': end,
                        'before_index': before, 'requested_after_first_rest_s': offset}
                    if before is None:
                        w.update(status='NO_PRECEDING_ACTIVE', after_index=None)
                    else:
                        target = rows[start][0]+offset
                        candidates = [j for j in range(start, end+1) if rows[j][0] >= target]
                        after = candidates[0] if candidates else None
                        w.update(after_index=after, intermediate_band_samples=start-before-1,
                            switch_bracket_width_s=D.from_float(rows[start][0])-D.from_float(rows[before][0]))
                        if after is None:
                            w['status'] = 'UNSUPPORTED_OFFSET'
                        else:
                            t0, i0, v0 = map(D.from_float, rows[before])
                            t1, i1, v1 = map(D.from_float, rows[after])
                            denominator = abs(i0)-abs(i1)
                            assert denominator > 0
                            w.update(status='SUPPORTED_RECORDED_PAIR', actual_after_first_rest_s=t1-D.from_float(rows[start][0]),
                                sample_separation_s=t1-t0, delta_voltage_V=v1-v0,
                                removed_current_amplitude_A=denominator, delta_current_A=i1-i0,
                                apparent_recovery_ratio_ohm=(v1-v0)/denominator, signed_delta_V_over_delta_I_ohm=(v1-v0)/(i1-i0))
                    expected_windows.append(w)
                prior_end = end
            assert len(expected_windows)-count_before == trace['window_slots']
        assert len(expected_windows) == len(report['windows'])
        for wanted, got in zip(expected_windows, report['windows'], strict=True):
            assert set(wanted) == set(got)
            for k, v in wanted.items():
                if type(v) is D:
                    close(got[k], v)
                else:
                    assert got[k] == v, k
    assert report['counts'] == {'complete_members': 5, 'source_rows': total, 'source_numeric_cells': total*3,
        'window_slots': len(expected_windows), 'supported_pairs': sum(w['status'] == 'SUPPORTED_RECORDED_PAIR' for w in expected_windows),
        'unsupported_offsets': sum(w['status'] == 'UNSUPPORTED_OFFSET' for w in expected_windows),
        'no_preceding_active': sum(w['status'] == 'NO_PRECEDING_ACTIVE' for w in expected_windows), 'clock_refused_records': clock_refusals}
    assert total == 176320 and report['compressed_source_bytes'] == 4838334
    return {'status': 'PASS', 'source_rows': total, 'numeric_cells': total*3, 'window_slots': len(expected_windows),
        'source_binary_decoder_reused': True, 'primary_sampling_function_called': False, 'Decimal_precision': 80,
        'numerical_absolute_plus_relative_guard': '1e-12', 'guard_is_physical_uncertainty': False, 'physical_validation': False}


if __name__ == '__main__':
    result = verify(record.load(record.HERE/'results/study.json'))
    path = record.HERE/'results/audit.json'
    if '--check' in sys.argv:
        assert path.read_bytes() == record.enc(result)
    else:
        with path.open('xb') as f:
            f.write(record.enc(result))
    print(json.dumps(result))
