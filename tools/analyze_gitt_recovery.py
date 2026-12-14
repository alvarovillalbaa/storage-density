"""Lossless trace-bit readback and complete recorded-delay summaries."""
import csv
from fractions import Fraction as F
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-recovery-v1'
OUT = OWNER/'docs/results/2026/11-21'
PINS = {'freeze.json': '0636d77a71a050cc77db3c874958a43a5f3f5ed8212deb1f436267db82984fe8',
    'results/study.json': 'c6c0934eb21608356a8b9d35a43c97a79b0b7eed6179da284f954914ad1e2da7',
    'results/audit.json': '51f0093b9c6b8dad19162ec83cf271882658c401a67227b434a07bc00d444109'}


def enc(v):
    return (json.dumps(v, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def trace_bits(study, text=None):
    if text is None:
        text = gzip.decompress((STAGE/'results/source-rows.csv.gz').read_bytes())
    assert hashlib.sha256(text).hexdigest() == study['source_hex_CSV_sha256']
    tapes = {t['rest_label_minutes']: hashlib.sha256() for t in study['traces']}
    counts = dict.fromkeys(tapes, 0)
    for row in csv.DictReader(io.StringIO(text.decode(), newline='')):
        m, i = int(row['rest_label_minutes']), int(row['source_row'])
        assert m in tapes and counts[m] == i
        values = [row[n] for n in ['time_s_hex', 'current_A_hex', 'voltage_V_hex']]
        assert all(float.fromhex(v).hex() == v for v in values)
        tapes[m].update(enc([i, *values]))
        counts[m] += 1
    for t in study['traces']:
        m = t['rest_label_minutes']
        assert counts[m] == t['rows'] and tapes[m].hexdigest() == t['source_binary64_hex_tape_sha256']
    return {'status': 'PASS', 'rows_bitwise_reopened': sum(counts.values()), 'numeric_cells_bitwise_reopened': 3*sum(counts.values()),
        'negative_zero_sign_preserved': True, 'binary_source_decoder_independent': False}


def outward(value, digits=8):
    x, scale = F(value), 10**digits
    lo = x.numerator*scale//x.denominator
    hi = -((-x.numerator*scale)//x.denominator)
    def label(n):
        a = abs(n)
        return ('-' if n < 0 else '')+str(a//scale)+'.'+str(a%scale).zfill(digits)
    result = [label(lo), label(hi)]
    assert F(result[0]) <= x <= F(result[1])
    return result


def stats(values):
    values = sorted(map(F, values))
    n = len(values)
    assert n
    median = values[n//2] if n%2 else (values[n//2-1]+values[n//2])/2
    return {'count': n, 'negative': sum(x < 0 for x in values), 'zero': sum(x == 0 for x in values),
        'minimum': outward(values[0]), 'median': outward(median), 'maximum': outward(values[-1])}


def analyze():
    assert all(sha(STAGE/n) == h for n, h in PINS.items())
    d = json.loads((STAGE/'results/study.json').read_bytes())
    bits = trace_bits(d)
    cards = []
    for t in d['traces']:
        m = t['rest_label_minutes']
        for offset in [0, 1, 10, 60]:
            rows = [w for w in d['windows'] if w['rest_label_minutes'] == m and w['requested_after_first_rest_s'] == offset]
            selected = [w for w in rows if w['status'] == 'SUPPORTED_RECORDED_PAIR']
            cards.append({'rest_label_minutes': m, 'requested_offset_s': offset, 'scheduled_slots': len(rows),
                'supported': len(selected), 'ratio_ohm': stats([w['apparent_recovery_ratio_ohm'] for w in selected]),
                'actual_delay_s': stats([w['actual_after_first_rest_s'] for w in selected]),
                'switch_bracket_width_s': stats([w['switch_bracket_width_s'] for w in selected])})
    rest_runs = {}
    for w in d['windows']:
        rest_runs.setdefault((w['rest_label_minutes'], w['first_rest_index']), {})[w['requested_after_first_rest_s']] = w
    deltas = []
    for (m, i), rows in rest_runs.items():
        assert set(rows) == {0, 1, 10, 60}
        if all(w['status'] == 'SUPPORTED_RECORDED_PAIR' for w in rows.values()):
            assert len({w['before_index'] for w in rows.values()}) == 1
            delta = F(rows[60]['apparent_recovery_ratio_ohm'])-F(rows[0]['apparent_recovery_ratio_ohm'])
            deltas.append(delta)
    fields = sorted({k for w in d['windows'] for k in w})
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for w in d['windows']:
        writer.writerow({k: '' if v is None else v for k, v in w.items()})
    table = stream.getvalue().encode()
    result = {'status': 'PASS', 'scientific_pins': PINS, 'counts': d['counts'], 'bitwise_source_readback': bits,
        'offset_cards': cards, 'complete_rest_run_quartets': len(rest_runs), 'supported_0_to_60_contrasts': stats(deltas),
        'positive_0_to_60_contrasts': sum(x > 0 for x in deltas), 'CSV_rows': len(d['windows']),
        'CSV_cells': len(d['windows'])*len(fields), 'window_CSV_sha256': hashlib.sha256(table).hexdigest(),
        'physical_R0_identified': False, 'physical_validation': False, 'causal_rest_duration_effect': False}
    return result, table


if __name__ == '__main__':
    result, table = analyze()
    path, csv_path = OUT/'gitt-recovery-analysis.json', OUT/'gitt-recovery-windows.csv'
    if '--check' in sys.argv:
        assert path.read_bytes() == enc(result) and csv_path.read_bytes() == table
    else:
        for target, body in [(path, enc(result)), (csv_path, table)]:
            with target.open('xb') as f:
                f.write(body)
    print(json.dumps({'status': 'PASS', 'counts': result['counts'], 'quartets': result['complete_rest_run_quartets'],
        'delay_delta': result['supported_0_to_60_contrasts'], 'positive_deltas': result['positive_0_to_60_contrasts'],
        'CSV_rows': result['CSV_rows'], 'CSV_cells': result['CSV_cells']}))
