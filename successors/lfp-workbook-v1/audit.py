"""Independent DOM/Decimal source and representation audit; no primary imports."""
import argparse
import csv
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as F
import gzip
import hashlib
import json
import re
from xml.dom import minidom
import zipfile
import record

MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
OFFICE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def document(raw):
    assert len(raw) <= 4194304 and b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper()
    return minidom.parseString(raw)


def text(node):
    return ''.join(n.data for n in node.childNodes if n.nodeType in [n.TEXT_NODE, n.CDATA_SECTION_NODE])


class Book:
    def __init__(self, path):
        self.archive = zipfile.ZipFile(path)
        infos = self.archive.infolist()
        assert len(infos) == len({x.filename for x in infos}) and sum(x.file_size for x in infos) <= 33554432
        assert all(not x.filename.startswith('/') and '..' not in x.filename.split('/') for x in infos)
        d = document(self.archive.read('xl/sharedStrings.xml'))
        self.strings = [''.join(text(n) for n in item.getElementsByTagNameNS(MAIN, 't')) for item in d.getElementsByTagNameNS(MAIN, 'si')]
        d.unlink()
        rels = document(self.archive.read('xl/_rels/workbook.xml.rels'))
        targets = {}
        for n in rels.documentElement.childNodes:
            if n.nodeType != n.ELEMENT_NODE:
                continue
            key, target = n.getAttribute('Id'), n.getAttribute('Target')
            assert key not in targets and not n.getAttribute('TargetMode') and target and not target.startswith('/') and '..' not in target.split('/')
            targets[key] = 'xl/' + target
        rels.unlink()
        d = document(self.archive.read('xl/workbook.xml'))
        self.names = {}
        for n in d.getElementsByTagNameNS(MAIN, 'sheet'):
            name = n.getAttribute('name')
            assert name not in self.names
            self.names[name] = targets[n.getAttributeNS(OFFICE, 'id')]
        d.unlink()

    def close(self):
        self.archive.close()

    def sheet(self, name):
        d = document(self.archive.read(self.names[name]))
        cells = {}
        for c in d.getElementsByTagNameNS(MAIN, 'c'):
            address = c.getAttribute('r')
            assert re.fullmatch(r'[A-Z]+[1-9]\d*', address) and address not in cells
            assert not c.getElementsByTagNameNS(MAIN, 'f')
            values = c.getElementsByTagNameNS(MAIN, 'v')
            if not values:
                assert not c.getElementsByTagNameNS(MAIN, 'is')
                continue
            assert len(values) == 1
            value, kind = text(values[0]), c.getAttribute('t') or 'n'
            if kind == 's':
                assert value.isdecimal() and 0 <= int(value) < len(self.strings)
                value = self.strings[int(value)]
            else:
                assert kind == 'n' and re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?', value)
            cells[address] = {'kind': kind, 'value': value}
        merges = [n.getAttribute('ref') for n in d.getElementsByTagNameNS(MAIN, 'mergeCell')]
        d.unlink()
        return cells, merges


def round15(lexeme):
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 15, ROUND_HALF_EVEN
        return F(+Decimal(lexeme))


def verify(d):
    assert d['version'] == record.VERSION and d['workbook_git_blob_sha1'] == 'db22067ed9b3d65264481d6d8e447f08c30f0787'
    assert d['limits'] == {'physical_validation': False, 'selected_measurement_range_known': False, 'per_point_uncertainty_calibrated': False,
        'author_export_algorithm_authenticated': False, 'article_row_mapping_authenticated': False, 'native_parameter_admission': False,
        'new_primary_measurements': 0, 'source_review_assessors': 1}, 'physical/source boundary'
    path = record.HERE / 'source/ocv_relaxation_24h.xlsx'
    raw = path.read_bytes()
    assert len(raw) == 466798 and hashlib.sha1(b'blob 466798\0' + raw).hexdigest() == d['workbook_git_blob_sha1']
    assert record.sha(path) == d['workbook_sha256'] == '9b8c541675256c08c24cc6ebeb486a46d07c533a70bf4dabcca4955dba90e08a'
    tape_path = record.HERE / d['cell_tape']['path']
    assert d['cell_tape']['path'] == 'results/cell-comparisons.json.gz'
    assert record.sha(tape_path) == d['cell_tape']['gzip_sha256'] and tape_path.stat().st_size == d['cell_tape']['gzip_bytes']
    with gzip.open(tape_path, 'rb') as f:
        tape_bytes = f.read(8388609)
    assert len(tape_bytes) == d['cell_tape']['logical_bytes'] <= 8388608 and hashlib.sha256(tape_bytes).hexdigest() == d['cell_tape']['logical_sha256']
    tape = json.loads(tape_bytes)
    assert len(tape) == 31702 and record.encoded(tape) == tape_bytes
    book = Book(path)
    try:
        names = ['24h_Charge_APR', '24h_Discharge_APR', '24h_Charge_BSE', '24h_Discharge_BSE']
        assert list(book.names) == d['workbook_sheets'] and len(book.names) == 17
        assert d['unselected_data_sheets'] == [x for x in book.names if x not in ['Header', *names]] and len(d['unselected_data_sheets']) == 12
        cells, merges = book.sheet('Header')
        metadata = {'cells': cells, 'merged_ranges': merges}
        assert metadata == record.load(record.HERE / 'header-transcription.json')
        assert record.digest(metadata) == d['Header_canonical_sha256'] and len(cells) == d['Header_cells'] and len(merges) == d['Header_merges']
        parent = record.OWNER / 'successors/ocv-relaxation-v1'
        specs = record.load(parent / 'inputs.json')['files']
        old = {x['id']: x['canonical_time_voltage_sha256'] for x in record.load(parent / 'results/study.json')['traces']}
        columns, sheets, traces, n = [], [], [], 0
        for k, (name, spec) in enumerate(zip(names, specs, strict=True)):
            cells, merges = book.sheet(name)
            with (parent / spec['path']).open(newline='') as f:
                table = list(csv.reader(f))
            labels, rows = table[0], table[1:]
            width = len(labels)
            assert len(rows) == 1441 and width in [4, 7] and not merges
            expected = {chr(65 + j) + str(i) for i in range(1, 1443) for j in range(width)}
            assert set(cells) == expected and [cells[chr(65 + j) + '1']['value'] for j in range(width)] == labels
            sheets.append({'sheet': name, 'member': book.names[name], 'rows': 1441, 'columns': width,
                'CSV_path': spec['path'], 'CSV_sha256': record.sha(parent / spec['path']), 'numeric_cells': len(rows) * width})
            for j, label in enumerate(labels):
                equal = lexical = rounded = 0
                errors, witnesses = [], []
                for i, row in enumerate(rows, 2):
                    assert len(row) == width
                    address = chr(65 + j) + str(i)
                    x = cells[address]
                    assert x['kind'] == 'n'
                    a, b = F(Decimal(x['value'])), F(Decimal(row[j]))
                    error = abs(a - b)
                    match = round15(x['value']) == b
                    assert tape[n] == [k, i, j + 1, x['value'], row[j], str(error), match], 'complete carried source-cell comparison'
                    n += 1
                    equal += a == b
                    lexical += x['value'] == row[j]
                    rounded += match
                    errors.append(error)
                    witnesses.append({'Excel_cell': address, 'XML_lexeme': x['value'], 'CSV_lexeme': row[j]})
                maximum = max(errors)
                columns.append({'sheet': name, 'column': label, 'column_number': j + 1, 'units': 'h' if j == 0 else 'V', 'cells': 1441,
                    'lexical_equal_cells': lexical, 'exact_rational_equal_cells': equal, 'round15_equal_cells': rounded,
                    'max_absolute_difference': str(maximum), 'max_difference_witness': witnesses[errors.index(maximum)]})
                if j:
                    identity = spec['id'] + ':SOC:' + str(int(label.rsplit('_', 1)[1].split('-')[0]))
                    digest = record.digest([(F(Decimal(row[0])), F(Decimal(row[j]))) for row in rows])
                    assert digest == old[identity]
                    traces.append({'id': identity, 'sheet': name, 'source_column': label, 'canonical_time_voltage_sha256': digest,
                        'old_source_identity_preserved': True})
        counts = {'numeric_cells': n, 'voltage_cells': 25938, 'timestamp_cells': 5764, 'selected_columns': len(columns), 'selected_sheets': len(sheets),
            'traces': len(traces), 'exact_rational_equal_cells': sum(x['exact_rational_equal_cells'] for x in columns),
            'round15_equal_cells': sum(x['round15_equal_cells'] for x in columns), 'lexical_equal_cells': sum(x['lexical_equal_cells'] for x in columns)}
        assert d['columns'] == columns and d['sheets'] == sheets and d['traces'] == traces and d['counts'] == counts
        assert n == 31702 and len(traces) == 18
        return {'status': 'PASS', 'version': record.VERSION, 'counts': counts, 'Header_cells': d['Header_cells'],
            'Header_merges': d['Header_merges'], 'primary_reader_or_study_imported': False,
            'numeric_cells_reparsed': n, 'old_trace_hashes_reproduced': len(traces), 'source_review_assessors': 1,
            'physical_uncertainty_or_article_mapping_authenticated': False}
    finally:
        book.close()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True)
    p.add_argument('--audit-sha256')
    a = p.parse_args()
    record.checked(a.freeze_sha256)
    source = record.HERE / 'results/study.json'
    assert record.sha(source) == a.study_sha256
    d = verify(record.load(source))
    d['study_sha256'] = a.study_sha256
    target = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert record.sha(target) == a.audit_sha256 and target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(target), 'counts': d['counts']}))
