"""Read the accepted complete thermal tape in place, with two number readers."""
import csv
from fractions import Fraction as Q
import gzip
import hashlib
import io
import math
import re
import record

PARENT = record.OWNER/'successors/gitt-thermal-intake-v1.0.1'
PINS = {'freeze.json': 'd2154be4d8a3eadec98c71454a667eb3a6f6449875c6323714d5e4bf8a465b90',
    'results/study.json': 'a88294499303e9766387e25b2b2f3dafbf80b1b01b6296e5a5998f52fdc51b8a',
    'results/audit.json': 'a562a4cd5f5e320c4296b9be7fc0ca29b06ff5fe486b638bb446c90b5aff02cd',
    'results/thermal-rows.csv.gz': '5ff498f37fe2553b0acf4350f0b88af8efe7626a1f2a0e89e50505c805699443'}
FIELDS = ['rest_label_minutes', 'source_row', 'time_s_hex', 'sensor_top_V_hex', 'sensor_bottom_V_hex']
MINUTES = [4, 8, 10, 16, 32]
ROWS = [27333, 45298, 53568, 79925, 151706]


def floating(token):
    value = float.fromhex(token)
    if not math.isfinite(value) or value.hex() != token:
        raise ValueError('canonical finite float hex')
    return Q(*value.as_integer_ratio())


def lexical(token):
    match = re.fullmatch(r'(-?)0x([01])\.([0-9a-f]{1,13})p([+-][0-9]{1,4})', token)
    if not match:
        raise ValueError('hex grammar')
    sign, leading, digits, power = match.groups()
    if not ((leading == '0' and digits == '0' and power == '+0') or len(digits) == 13):
        raise ValueError('hex precision')
    exponent = int(power)-4*len(digits)
    if not -1100 <= exponent <= 1023:
        raise ValueError('hex exponent')
    result = Q(int(leading+digits, 16))*Q(2)**exponent
    return -result if sign else result


def accepted():
    for name, digest in PINS.items():
        if record.sha(PARENT/name) != digest:
            raise ValueError('accepted thermal source:'+name)
    report, audit = [record.load(PARENT/n) for n in ['results/study.json', 'results/audit.json']]
    if report['status'] != 'PASS' or audit['status'] != 'PASS' or audit['study_sha256'] != PINS['results/study.json']:
        raise ValueError('accepted thermal audit binding')
    return report


def traces(independent=False):
    parent = accepted()
    tape = parent['thermal_table']
    with gzip.open(PARENT/'results/thermal-rows.csv.gz', 'rb') as stream:
        raw = stream.read(33554433)
    if len(raw) > 33554432 or len(raw) != tape['canonical_bytes'] or hashlib.sha256(raw).hexdigest() != tape['canonical_sha256']:
        raise ValueError('canonical thermal tape')
    reader = csv.DictReader(io.StringIO(raw.decode(), newline=''))
    if reader.fieldnames != FIELDS:
        raise ValueError('thermal table schema')
    parser = lexical if independent else floating
    for minutes, count, old in zip(MINUTES, ROWS, parent['traces'], strict=True):
        points, digest = [], hashlib.sha256()
        for i in range(count):
            row = next(reader)
            if row['rest_label_minutes'] != str(minutes) or row['source_row'] != str(i) or set(row) != set(FIELDS):
                raise ValueError('complete thermal cohort/order')
            tokens = [row[name] for name in FIELDS[2:]]
            values = [parser(t) for t in tokens]
            digest.update(record.encoded([i, *tokens]))
            points.append((values[1], values[2], i))
        if old['rest_label_minutes'] != minutes or digest.hexdigest() != old['thermal_hex_rows_sha256']:
            raise ValueError('accepted whole-trace numeric identity')
        yield minutes, points
    if next(reader, None) is not None:
        raise ValueError('extra thermal row')
