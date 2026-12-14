"""Complete recovered source cohort under unchanged registered sampling rules."""
import csv
import gzip
import hashlib
import io
import json
import sys
import record
import wire


def analyze():
    cohorts, members, response = wire.read_cohort()
    p = record.load(record.HERE/'protocol.json')
    traces, windows = [], []
    numerical = io.StringIO(newline='')
    writer = csv.writer(numerical, lineterminator='\n')
    writer.writerow(['rest_label_minutes', 'source_row', 'time_s_hex', 'current_A_hex', 'voltage_V_hex'])
    for rows, item in zip(cohorts, members, strict=True):
        label = item['rest_label_minutes']
        tape = hashlib.sha256()
        for i, row in enumerate(rows):
            values = [v.hex() for v in row]
            writer.writerow([label, i, *values])
            tape.update(record.enc([i, *values]))
        result = response.analyze(rows)
        ws = result.pop('windows')
        for w in ws:
            windows.append({'rest_label_minutes': label, **w})
        traces.append({**item, **result, 'source_binary64_hex_tape_sha256': tape.hexdigest(),
            'first_time_s': rows[0][0], 'last_time_s': rows[-1][0],
            'current_range_A': [min(r[1] for r in rows), max(r[1] for r in rows)],
            'voltage_range_V': [min(r[2] for r in rows), max(r[2] for r in rows)],
            'window_slots': len(ws)})
    points_raw = numerical.getvalue().encode()
    points = gzip.compress(points_raw, compresslevel=6, mtime=0)
    summary = {'status': 'PASS', 'version': p['version'], 'protocol_sha256': record.sha(record.HERE/'protocol.json'),
        'parent_preparation_freeze_sha256': record.PIN, 'source_admission': 'COMPLETE_ELECTRICAL_COHORT',
        'traces': traces, 'windows': windows,
        'counts': {'complete_members': len(traces), 'source_rows': sum(t['source_samples'] for t in traces),
            'source_numeric_cells': 3*sum(t['source_samples'] for t in traces), 'window_slots': len(windows),
            'supported_pairs': sum(w['status'] == 'SUPPORTED_RECORDED_PAIR' for w in windows),
            'unsupported_offsets': sum(w['status'] == 'UNSUPPORTED_OFFSET' for w in windows),
            'no_preceding_active': sum(w['status'] == 'NO_PRECEDING_ACTIVE' for w in windows),
            'clock_refused_records': sum(t['status'] == 'REFUSED_CLOCK_REVERSAL' for t in traces)},
        'source_hex_CSV_sha256': hashlib.sha256(points_raw).hexdigest(),
        'source_hex_CSV_gzip_sha256': hashlib.sha256(points).hexdigest(),
        'compressed_source_bytes': sum(t['compressed_bytes'] for t in traces),
        'sampling_and_decoder_parent_code_reused_unchanged': True, 'source_code_executed': False,
        'arbitrary_unpickling': False, 'whole_archive_publisher_SHA256_verified': False,
        'physical_parameters_identified': False, 'physical_validation': False, 'native_admission': False, 'fit_performed': False,
        'limits': p['limits'], 'unit_roles': p['units']}
    return summary, points


if __name__ == '__main__':
    report, rows = analyze()
    target = record.HERE/'results'
    if '--check' in sys.argv:
        assert (target/'study.json').read_bytes() == record.enc(report) and (target/'source-rows.csv.gz').read_bytes() == rows
    else:
        target.mkdir()
        for name, body in [('study.json', record.enc(report)), ('source-rows.csv.gz', rows)]:
            with (target/name).open('xb') as f:
                f.write(body)
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(target/'study.json'), 'counts': report['counts']}))
