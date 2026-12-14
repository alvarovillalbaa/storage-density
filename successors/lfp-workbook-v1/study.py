"""Complete exact XLSX/CSV reconciliation; no battery model fitting."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
import re
import reader
import record

PARENT = record.OWNER / 'successors/ocv-relaxation-v1'
SHEETS = ['24h_Charge_APR', '24h_Discharge_APR', '24h_Charge_BSE', '24h_Discharge_BSE']


def calculate():
    path = record.HERE / 'source/ocv_relaxation_24h.xlsx'
    assert path.stat().st_size == 466798 and record.sha(path) == '9b8c541675256c08c24cc6ebeb486a46d07c533a70bf4dabcca4955dba90e08a'
    book = reader.Workbook(path)
    try:
        header, merges = book.sheet('Header')
        metadata = {'cells': header, 'merged_ranges': merges}
        assert metadata == record.load(record.HERE / 'header-transcription.json')
        specs = record.load(PARENT / 'inputs.json')['files']
        old = {t['id']: t['canonical_time_voltage_sha256'] for t in record.load(PARENT / 'results/study.json')['traces']}
        columns, traces, sheets, tape = [], [], [], []
        for k, (name, spec) in enumerate(zip(SHEETS, specs, strict=True)):
            cells, selected_merges = book.sheet(name)
            with (PARENT / spec['path']).open(newline='') as f:
                table = list(csv.reader(f))
            assert len(table) == 1442 and len(table[0]) in [4, 7] and not selected_merges
            width = len(table[0])
            expected = {chr(65 + j) + str(i) for i in range(1, 1443) for j in range(width)}
            assert set(cells) == expected, 'complete selected rectangle'
            assert [cells[chr(65 + j) + '1']['value'] for j in range(width)] == table[0]
            sheets.append({'sheet': name, 'member': book.sheets[name], 'rows': 1441, 'columns': width,
                'CSV_path': spec['path'], 'CSV_sha256': record.sha(PARENT / spec['path']), 'numeric_cells': 1441 * width})
            for j, label in enumerate(table[0]):
                exact = lexical = rounded = 0
                largest, witness = F(-1), None
                for i, row in enumerate(table[1:], 2):
                    assert len(row) == width
                    cell = cells[chr(65 + j) + str(i)]
                    assert cell['kind'] == 'n' and reader.NUMBER.fullmatch(row[j])
                    a, b = F(cell['value']), F(row[j])
                    difference = abs(a - b)
                    match = reader.round15(a) == b
                    exact += a == b
                    lexical += cell['value'] == row[j]
                    rounded += match
                    if difference > largest:
                        largest, witness = difference, {'Excel_cell': chr(65 + j) + str(i), 'XML_lexeme': cell['value'], 'CSV_lexeme': row[j]}
                    tape.append([k, i, j + 1, cell['value'], row[j], str(difference), match])
                columns.append({'sheet': name, 'column': label, 'column_number': j + 1, 'units': 'h' if j == 0 else 'V',
                    'cells': 1441, 'lexical_equal_cells': lexical, 'exact_rational_equal_cells': exact, 'round15_equal_cells': rounded,
                    'max_absolute_difference': str(largest), 'max_difference_witness': witness})
                if j:
                    identity = spec['id'] + ':SOC:' + str(int(re.search(r'_(\d+)-SOC$', label).group(1)))
                    digest = record.digest([(F(r[0]), F(r[j])) for r in table[1:]])
                    assert digest == old[identity], 'old CSV canonical trace unchanged'
                    traces.append({'id': identity, 'sheet': name, 'source_column': label,
                        'canonical_time_voltage_sha256': digest, 'old_source_identity_preserved': True})
        return {'version': record.VERSION, 'workbook_sha256': record.sha(path), 'workbook_git_blob_sha1': 'db22067ed9b3d65264481d6d8e447f08c30f0787',
            'workbook_sheets': list(book.sheets), 'unselected_data_sheets': [n for n in book.sheets if n not in ['Header', *SHEETS]],
            'Header_cells': len(header), 'Header_merges': len(merges), 'Header_canonical_sha256': record.digest(metadata),
            'sheets': sheets, 'columns': columns, 'traces': traces,
            'counts': {'numeric_cells': len(tape), 'voltage_cells': 25938, 'timestamp_cells': 5764, 'selected_columns': len(columns), 'selected_sheets': len(sheets),
                'traces': len(traces), 'exact_rational_equal_cells': sum(x['exact_rational_equal_cells'] for x in columns),
                'round15_equal_cells': sum(x['round15_equal_cells'] for x in columns), 'lexical_equal_cells': sum(x['lexical_equal_cells'] for x in columns)},
            'limits': {'physical_validation': False, 'selected_measurement_range_known': False, 'per_point_uncertainty_calibrated': False,
                'author_export_algorithm_authenticated': False, 'article_row_mapping_authenticated': False, 'native_parameter_admission': False,
                'new_primary_measurements': 0, 'source_review_assessors': 1}}, tape
    finally:
        book.close()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    a = p.parse_args()
    record.checked(a.freeze_sha256)
    target = record.HERE / 'results/study.json'
    if a.mode == 'replay':
        assert record.sha(target) == a.study_sha256
    result, tape = calculate()
    raw, payload = record.encoded(tape), record.tape(record.encoded(tape))
    result['cell_tape'] = {'path': 'results/cell-comparisons.json.gz', 'logical_bytes': len(raw), 'logical_sha256': hashlib.sha256(raw).hexdigest(),
        'gzip_bytes': len(payload), 'gzip_sha256': hashlib.sha256(payload).hexdigest()}
    if a.mode == 'capture':
        (record.HERE / 'results').mkdir(exist_ok=True)
        with (record.HERE / result['cell_tape']['path']).open('xb') as f:
            f.write(payload)
        record.write(target, result)
    else:
        assert (record.HERE / result['cell_tape']['path']).read_bytes() == payload
        assert target.read_bytes() == record.encoded(result), 'exact study replay'
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(target), 'counts': result['counts']}))
