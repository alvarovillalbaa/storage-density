from fractions import Fraction as F
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import audit
import reader
import record


def package(path, cells=None, strings=None, target='worksheets/sheet1.xml', mode='', extra=None):
    cells = cells if cells is not None else '<c r="A1" t="s"><v>0</v></c><c r="B2"><v>3.2850000000000001</v></c>'
    strings = strings if strings is not None else '<si><r><t>rich</t></r><r><t> text</t></r></si>'
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('xl/sharedStrings.xml', '<sst xmlns="'+reader.NS+'">'+strings+'</sst>')
        z.writestr('xl/workbook.xml', '<workbook xmlns="'+reader.NS+'" xmlns:r="'+reader.REL+'"><sheets><sheet name="Header" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="'+target+'"'+mode+'/></Relationships>')
        z.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="'+reader.NS+'"><sheetData><row r="1">'+cells+'</row></sheetData><mergeCells><mergeCell ref="B2:B3"/></mergeCells></worksheet>')
        if extra:
            z.writestr(*extra)


class WorkbookControls(unittest.TestCase):
    def compare(self, text):
        self.assertEqual(reader.round15(F(text)), audit.round15(text))

    def test_zero(self):
        self.compare('0')

    def test_normal(self):
        self.compare('3.2850000000000001')

    def test_negative(self):
        self.compare('-3.2850000000000001')

    def test_small_scientific(self):
        self.compare('1.6666666666666666E-2')

    def test_even_tie(self):
        self.assertEqual(reader.round15(F('1.234567890123445')), F('1.23456789012344'))
        self.compare('1.234567890123445')

    def test_odd_tie(self):
        self.assertEqual(reader.round15(F('1.234567890123455')), F('1.23456789012346'))
        self.compare('1.234567890123455')

    def test_decimal_carry(self):
        self.assertEqual(reader.round15(F('9.999999999999999')), 10)
        self.compare('9.999999999999999')

    def test_cross_scale_grid(self):
        for exponent in range(-8, 9):
            for sign in [-1, 1]:
                q = sign * F(12345678901234567, 10**16) * F(10)**exponent
                from decimal import Decimal, localcontext
                with localcontext() as c:
                    c.prec = 60
                    lexical = str(Decimal(q.numerator) / Decimal(q.denominator))
                self.compare(lexical)

    def check_package(self, **kwargs):
        with tempfile.TemporaryDirectory(prefix='en02-workbook-control-') as td:
            p = Path(td) / 'fixture.xlsx'
            package(p, **kwargs)
            out = []
            for kind in [reader.Workbook, audit.Book]:
                book = kind(p)
                try:
                    out.append(book.sheet('Header'))
                finally:
                    book.close()
            self.assertEqual(out[0], out[1])
            return out[0]

    def test_rich_shared_string(self):
        cells, _ = self.check_package()
        self.assertEqual(cells['A1']['value'], 'rich text')

    def test_merged_blank_not_filled(self):
        cells, merges = self.check_package()
        self.assertEqual(merges, ['B2:B3'])
        self.assertNotIn('B3', cells)

    def test_original_numeric_lexeme(self):
        cells, _ = self.check_package()
        self.assertEqual(cells['B2']['value'], '3.2850000000000001')

    def rejects(self, **kwargs):
        with tempfile.TemporaryDirectory(prefix='en02-workbook-refusal-') as td:
            p = Path(td) / 'fixture.xlsx'
            package(p, **kwargs)
            for kind in [reader.Workbook, audit.Book]:
                book = None
                try:
                    with self.assertRaises(AssertionError):
                        book = kind(p)
                        book.sheet('Header')
                finally:
                    if book:
                        book.close()

    def test_formula_cache_refused(self):
        self.rejects(cells='<c r="A1"><f>1+2</f><v>3</v></c>')

    def test_duplicate_value_cell_refused(self):
        self.rejects(cells='<c r="A1"><v>1</v></c><c r="A1"><v>2</v></c>')

    def test_missing_shared_string_refused(self):
        self.rejects(cells='<c r="A1" t="s"><v>999</v></c>')

    def test_nan_refused(self):
        self.rejects(cells='<c r="A1"><v>NaN</v></c>')

    def test_doctype_refused(self):
        for parser in [reader.xml, audit.document]:
            with self.assertRaises(AssertionError):
                parser(b'<!DOCTYPE a [<!ENTITY b "boom">]><a>&b;</a>')

    def test_relationship_escape_refused(self):
        self.rejects(target='../outside.xml')

    def test_external_relationship_refused(self):
        self.rejects(target='https://example.invalid/source', mode=' TargetMode="External"')

    def test_archive_escape_refused(self):
        self.rejects(extra=('../outside.xml', '<x/>'))

    def test_duplicate_json_key_refused(self):
        with tempfile.TemporaryDirectory(prefix='en02-workbook-json-') as td:
            p = Path(td) / 'fixture.json'
            p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):
                record.load(p)


if __name__ == '__main__':
    unittest.main()
