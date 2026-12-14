"""Lexical exact-rational channel/clock audit; binary decoder explicitly shared."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from fractions import Fraction as F
import gzip
import hashlib
import io
import json
import re
import zipfile

from acquire import archive_gate
import data_only_thermal
import record


def hexadecimal(token):
    match = re.fullmatch(r'(-?)0x([01])\.([0-9a-f]{1,13})p([+-][0-9]{1,4})', token)
    assert match, 'hexadecimal grammar'
    sign, leading, digits, power = match.groups()
    assert (leading == '0' and digits == '0' and power == '+0') or len(digits) == 13
    exponent = int(power)-4*len(digits)
    assert -1100 <= exponent <= 1023
    significand = int(leading+digits, 16)
    value = F(significand)*(F(2)**exponent)
    return -value if sign else value


def statistics(rows, names):
    bounds = [[None, None] for _ in names]
    previous = first = None
    zero = reverse = positive = 0
    smallest = largest = None
    count = 0
    times = []
    for row in rows:
        assert len(row) == 3
        count += 1
        times.append(row[0])
        if first is None:
            first = row[0]
        if previous is not None:
            step = row[0]-previous
            if step < 0:
                reverse += 1
            elif step == 0:
                zero += 1
            else:
                positive += 1
                smallest = step if smallest is None or step < smallest else smallest
                largest = step if largest is None or step > largest else largest
        previous = row[0]
        for j, value in enumerate(row):
            if bounds[j][0] is None or value < bounds[j][0]:
                bounds[j][0] = value
            if bounds[j][1] is None or value > bounds[j][1]:
                bounds[j][1] = value
    assert count > 0
    return {'rows': count, 'numeric_cells': count*3, 'time_first_s': str(first), 'time_last_s': str(previous),
            'time_range_s': list(map(str, bounds[0])), 'zero_time_steps': zero,
            'reverse_time_steps': reverse, 'positive_time_steps': positive,
            'positive_cadence_range_s': None if positive == 0 else list(map(str, [smallest, largest])),
            'channels': {name: {'range': list(map(str, values))} for name, values in zip(names, bounds, strict=True)}}, times


def pairing(t, e):
    result = {'status': 'LITERAL_SHARED_ORIGIN_HYPOTHESIS_ONLY', 'common_physical_clock_established': False}
    for values in [t, e]:
        if any(values[j] < values[j-1] for j in range(1, len(values))):
            return dict(result, status='REFUSED_CLOCK_REVERSAL')
    unique = sorted(set(t))
    inside = bisect_right(e, t[-1])-bisect_left(e, t[0])
    tc, ec = Counter(t), Counter(e)
    shared = tc.keys() & ec.keys()
    brackets = 0
    widths = []
    for value in e:
        if value in shared:
            continue
        j = bisect_left(unique, value)
        if 0 < j < len(unique):
            brackets += 1
            widths.append(unique[j]-unique[j-1])
    return dict(result, electrical_rows_inside_closed_thermal_span=inside,
                electrical_rows_at_thermal_timestamp=sum(ec[value] for value in shared),
                unique_shared_timestamps=len(shared),
                equal_timestamp_row_pairs=sum(tc[value]*ec[value] for value in shared),
                bracketed_electrical_rows=brackets,
                maximum_bracket_width_s=str(max(widths)) if widths else None)


def expected(p, pin):
    plan = record.load(record.SOURCE/'acquisition-plan.json')
    receipt = record.load(record.SOURCE/'acquisition-browser.json')
    assert receipt['status'] == 'PASS' and receipt['transport_headers_verified'] is False
    path = record.SOURCE/receipt['raw_path']
    assert path.stat().st_size == p['whole_archive_bytes'] and record.sha(path) == p['whole_archive_sha256']
    assert archive_gate(path, plan) == receipt['complete_archive_gate']
    archive_bytes = path.read_bytes()
    old_plan = record.load(record.OWNER/'successors/gitt-recovery-v1/acquisition-plan.json')
    for request in old_plan['requests']:
        assert archive_bytes[request['start']:request['end']+1] == (record.OWNER/'successors/gitt-recovery-v1/source'/(request['id']+'.deflate')).read_bytes()
    tape_path = record.HERE/'results/thermal-rows.csv.gz'
    raw = record.tape(tape_path)
    thermal_reader = csv.DictReader(io.StringIO(raw.decode(), newline=''))
    assert thermal_reader.fieldnames == ['rest_label_minutes', 'source_row', 'time_s_hex', 'sensor_top_V_hex', 'sensor_bottom_V_hex']
    traces = []
    with zipfile.ZipFile(path) as archive, gzip.open(record.OWNER/'successors/gitt-recovery-v1/results/source-rows.csv.gz', 'rt', newline='') as electrical_stream:
        electrical_reader = csv.DictReader(electrical_stream)
        assert electrical_reader.fieldnames == ['rest_label_minutes', 'source_row', 'time_s_hex', 'current_A_hex', 'voltage_V_hex']
        for minutes, tn, en in zip(p['cohort_minutes'], p['expected_thermal_rows'], p['expected_electrical_rows'], strict=True):
            thermal_name, electrical_name = f'heat_sensor_tr_{minutes}mins.npy', f'I-V_cycler_tr_{minutes}mins.npy'
            # This safety profile is shared. Independent source decoding is not claimed.
            binary_rows = data_only_thermal.decode(archive.read(thermal_name))
            assert len(binary_rows) == tn
            row_digest = hashlib.sha256()

            def thermal_values():
                for j, binary in enumerate(binary_rows):
                    row = next(thermal_reader)
                    assert set(row) == set(thermal_reader.fieldnames) and None not in row.values()
                    tokens = [row[key] for key in thermal_reader.fieldnames[2:]]
                    assert row['rest_label_minutes'] == str(minutes) and row['source_row'] == str(j)
                    assert tokens == [value.hex() for value in binary]
                    row_digest.update(record.encoded([j, *tokens]))
                    yield tuple(map(hexadecimal, tokens))

            def electrical_values():
                for j in range(en):
                    row = next(electrical_reader)
                    assert set(row) == set(electrical_reader.fieldnames) and None not in row.values()
                    assert row['rest_label_minutes'] == str(minutes) and row['source_row'] == str(j)
                    yield tuple(hexadecimal(row[key]) for key in electrical_reader.fieldnames[2:])

            ts, thermal_times = statistics(thermal_values(), ['time_s', 'sensor_top_V', 'sensor_bottom_V'])
            es, electrical_times = statistics(electrical_values(), ['time_s', 'current_A', 'voltage_V'])
            traces.append({'rest_label_minutes': minutes, 'thermal_member': thermal_name, 'electrical_member': electrical_name,
                           'thermal_hex_rows_sha256': row_digest.hexdigest(), 'thermal': ts, 'electrical': es,
                           'literal_pair': pairing(thermal_times, electrical_times)})
        assert next(thermal_reader, None) is None and next(electrical_reader, None) is None
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin,
            'whole_archive_sha256': p['whole_archive_sha256'], 'whole_archive_bytes': p['whole_archive_bytes'],
            'complete_directory_entries_CRC_checked': 12, 'old_compressed_electrical_members_equal': 5,
            'old_electrical_numeric_cells_equal': sum(p['expected_electrical_rows'])*3,
            'counts': {'thermal_members': 5, 'electrical_members': 5, 'thermal_rows': sum(p['expected_thermal_rows']),
                       'electrical_rows': sum(p['expected_electrical_rows']), 'thermal_numeric_cells': sum(p['expected_thermal_rows'])*3},
            'traces': traces,
            'thermal_table': {'path': 'results/thermal-rows.csv.gz', 'canonical_bytes': len(raw), 'gzip_bytes': tape_path.stat().st_size,
                              'canonical_sha256': hashlib.sha256(raw).hexdigest(), 'gzip_sha256': record.sha(tape_path)},
            'units': p['units'], 'limits': p['limits'], 'new_measurements': 0,
            'calibrated_heat_flow_or_temperature': False, 'physical_clock_synchronization': False,
            'source_code_executed': False, 'arbitrary_unpickling': False,
            'physical_validation': False, 'native_admission': False, 'fit_performed': False}


def verify(report, wanted):
    assert report == wanted, 'complete source/clock/claim readback differs'
    return {'status': 'PASS', 'thermal_rows': wanted['counts']['thermal_rows'],
            'electrical_rows': wanted['counts']['electrical_rows'],
            'numeric_cells': 3*(wanted['counts']['thermal_rows']+wanted['counts']['electrical_rows']),
            'primary_statistics_or_pairing_called': False, 'source_binary_decoder_shared': True,
            'hexadecimal_reader': 'independent lexical exact binary-rational',
            'pairing': 'bisect and multiplicity intersection versus primary monotone merge',
            'physical_clock_synchronization': False, 'physical_validation': False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256')
    args = parser.parse_args()
    p = record.checked(args.freeze_sha256)
    study_path = record.HERE/'results/study.json'
    assert record.sha(study_path) == args.study_sha256
    result = verify(record.load(study_path), expected(p, args.freeze_sha256))
    result['study_sha256'] = args.study_sha256
    result['freeze_sha256'] = args.freeze_sha256
    path = record.HERE/'results/audit.json'
    if args.action == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.audit_sha256 and record.load(path) == result
    print(json.dumps(result))


if __name__ == '__main__':
    main()
