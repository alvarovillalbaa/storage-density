"""Complete publisher object to raw-voltage tape and literal clock summaries."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import zipfile

from acquire import archive_gate
import data_only_thermal
import kernel
import record

FIELDS = ['rest_label_minutes', 'source_row', 'time_s_hex', 'sensor_top_V_hex', 'sensor_bottom_V_hex']


def source(p):
    plan = record.load(record.SOURCE/'acquisition-plan.json')
    receipt = record.load(record.SOURCE/'acquisition-browser.json')
    assert receipt['status'] == 'PASS' and receipt['transport_headers_verified'] is False
    path = record.SOURCE/receipt['raw_path']
    assert record.sha(path) == p['whole_archive_sha256'] and path.stat().st_size == p['whole_archive_bytes']
    assert archive_gate(path, plan) == receipt['complete_archive_gate']
    old = record.load(record.OWNER/'successors/gitt-recovery-v1/acquisition-plan.json')
    raw = path.read_bytes()
    for request in old['requests']:
        retained = record.OWNER/'successors/gitt-recovery-v1/source'/(request['id']+'.deflate')
        assert raw[request['start']:request['end']+1] == retained.read_bytes()
    return path


def run(p, pin):
    path = source(p)
    electrical_decoder = record.module('_gti_electrical_decoder', record.OWNER/'successors/gitt-step-v1/data_only_npy.py')
    old_tape = record.OWNER/'successors/gitt-recovery-v1/results/source-rows.csv.gz'
    text = io.StringIO(newline='')
    writer = csv.writer(text, lineterminator='\n')
    writer.writerow(FIELDS)
    traces = []
    with zipfile.ZipFile(path) as archive, gzip.open(old_tape, 'rt', newline='') as old_stream:
        old_rows = csv.DictReader(old_stream)
        assert old_rows.fieldnames == ['rest_label_minutes', 'source_row', 'time_s_hex', 'current_A_hex', 'voltage_V_hex']
        for minutes, tn, en in zip(p['cohort_minutes'], p['expected_thermal_rows'], p['expected_electrical_rows'], strict=True):
            thermal_name = f'heat_sensor_tr_{minutes}mins.npy'
            electrical_name = f'I-V_cycler_tr_{minutes}mins.npy'
            thermal = data_only_thermal.decode(archive.read(thermal_name))
            electrical = electrical_decoder.decode(archive.read(electrical_name))
            assert len(thermal) == tn and len(electrical) == en
            thermal_tape = hashlib.sha256()
            for index, row in enumerate(thermal):
                tokens = [value.hex() for value in row]
                writer.writerow([minutes, index, *tokens])
                thermal_tape.update(record.encoded([index, *tokens]))
            for index, row in enumerate(electrical):
                old = next(old_rows)
                assert [old[k] for k in old_rows.fieldnames] == [str(minutes), str(index), *[value.hex() for value in row]]
            traces.append({'rest_label_minutes': minutes, 'thermal_member': thermal_name,
                           'electrical_member': electrical_name,
                           'thermal_hex_rows_sha256': thermal_tape.hexdigest(),
                           'thermal': kernel.summarize(thermal, ['time_s', 'sensor_top_V', 'sensor_bottom_V']),
                           'electrical': kernel.summarize(electrical, ['time_s', 'current_A', 'voltage_V']),
                           'literal_pair': kernel.literal_pair(thermal, electrical)})
        assert next(old_rows, None) is None
    raw = text.getvalue().encode()
    compressed = record.compress(raw)
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin,
              'whole_archive_sha256': record.sha(path), 'whole_archive_bytes': path.stat().st_size,
              'complete_directory_entries_CRC_checked': 12, 'old_compressed_electrical_members_equal': 5,
              'old_electrical_numeric_cells_equal': sum(p['expected_electrical_rows'])*3,
              'counts': {'thermal_members': 5, 'electrical_members': 5, 'thermal_rows': sum(p['expected_thermal_rows']),
                         'electrical_rows': sum(p['expected_electrical_rows']), 'thermal_numeric_cells': sum(p['expected_thermal_rows'])*3},
              'traces': traces,
              'thermal_table': {'path': 'results/thermal-rows.csv.gz', 'canonical_bytes': len(raw), 'gzip_bytes': len(compressed),
                                'canonical_sha256': hashlib.sha256(raw).hexdigest(), 'gzip_sha256': hashlib.sha256(compressed).hexdigest()},
              'units': p['units'], 'limits': p['limits'], 'new_measurements': 0,
              'calibrated_heat_flow_or_temperature': False, 'physical_clock_synchronization': False,
              'source_code_executed': False, 'arbitrary_unpickling': False,
              'physical_validation': False, 'native_admission': False, 'fit_performed': False}
    return result, compressed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256')
    args = parser.parse_args()
    p = record.checked(args.freeze_sha256)
    result, compressed = run(p, args.freeze_sha256)
    path, tape = record.HERE/'results/study.json', record.HERE/'results/thermal-rows.csv.gz'
    if args.action == 'capture':
        assert not path.exists() and not tape.exists()
        record.write(path, result)
        with tape.open('xb') as stream:
            stream.write(compressed)
    else:
        assert record.sha(path) == args.study_sha256 and record.load(path) == result and tape.read_bytes() == compressed
    print(json.dumps({'status': 'PASS', 'counts': result['counts'], 'table_bytes': len(compressed), 'study_sha256': record.sha(path)}))


if __name__ == '__main__':
    main()
