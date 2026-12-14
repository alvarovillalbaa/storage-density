"""Bounded ElementTree OOXML reader; no formulas or archive extraction."""
from fractions import Fraction as F
import re
import xml.etree.ElementTree as E
import zipfile

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NUMBER = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z')


def xml(raw):
    assert len(raw) <= 4194304 and b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(), 'bounded entity-free XML'
    return E.fromstring(raw)


class Workbook:
    def __init__(self, path):
        self.z = zipfile.ZipFile(path)
        names = self.z.namelist()
        assert len(names) == len(set(names)) and sum(i.file_size for i in self.z.infolist()) <= 33554432
        assert all(not n.startswith('/') and '..' not in n.split('/') for n in names)
        self.strings = [''.join(x.text or '' for x in item.iter('{'+NS+'}t')) for item in xml(self.z.read('xl/sharedStrings.xml'))]
        rels = {}
        for r in xml(self.z.read('xl/_rels/workbook.xml.rels')):
            assert r.get('TargetMode') != 'External' and r.get('Id') not in rels
            target = r.get('Target')
            assert target and not target.startswith('/') and '..' not in target.split('/')
            rels[r.get('Id')] = 'xl/' + target
        self.sheets = {}
        for s in xml(self.z.read('xl/workbook.xml')).iter('{'+NS+'}sheet'):
            name = s.get('name')
            assert name not in self.sheets
            self.sheets[name] = rels[s.get('{'+REL+'}id')]

    def close(self):
        self.z.close()

    def sheet(self, name):
        root = xml(self.z.read(self.sheets[name]))
        cells = {}
        for c in root.iter('{'+NS+'}c'):
            address = c.get('r')
            assert address and re.fullmatch(r'[A-Z]+[1-9]\d*', address) and address not in cells
            assert c.find('{'+NS+'}f') is None, 'formula cells not admitted'
            v = c.find('{'+NS+'}v')
            if v is None:
                assert c.find('{'+NS+'}is') is None, 'unsupported inline string'
                continue
            kind, value = c.get('t', 'n'), v.text
            if kind == 's':
                assert value.isdigit() and int(value) < len(self.strings)
                value = self.strings[int(value)]
            else:
                assert kind == 'n' and NUMBER.fullmatch(value), 'finite numeric cell'
            cells[address] = {'kind': kind, 'value': value}
        merges = [x.get('ref') for x in root.iter('{'+NS+'}mergeCell')]
        assert len(merges) == len(set(merges))
        return cells, merges


def round15(q):
    if not q:
        return F(0)
    sign, x = (-1 if q < 0 else 1), abs(q)
    power = len(str(x.numerator)) - len(str(x.denominator))
    while x < F(10) ** power:
        power -= 1
    while x >= F(10) ** (power + 1):
        power += 1
    scale = F(10) ** (14 - power)
    value = x * scale
    a, b = divmod(value.numerator, value.denominator)
    a += 2 * b > value.denominator or 2 * b == value.denominator and a % 2 == 1
    return sign * F(a) / scale
