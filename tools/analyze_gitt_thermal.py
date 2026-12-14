"""Presentation of all admitted raw voltage channels and literal clocks."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-thermal-intake-v1.0.1'
SOURCE = OWNER/'successors/gitt-thermal-intake-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record


def pins():
    result = record.load(OUT/'gitt-thermal-pins.json')
    assert set(result) == {'freeze.json', 'results/study.json', 'results/audit.json'}
    assert result['freeze.json'] == 'd2154be4d8a3eadec98c71454a667eb3a6f6449875c6323714d5e4bf8a465b90'
    for name, digest in result.items():
        assert record.sha(STAGE/name) == digest
    record.checked(result['freeze.json'])
    return result


def analyze():
    scientific = pins()
    d = record.load(STAGE/'results/study.json')
    a = record.load(STAGE/'results/audit.json')
    assert d['status'] == a['status'] == 'PASS' and a['study_sha256'] == scientific['results/study.json']
    tables = {'clocks': [], 'channels': [], 'pairing': []}
    for trace in d['traces']:
        m = trace['rest_label_minutes']
        for kind in ['thermal', 'electrical']:
            s = trace[kind]
            cadence = s['positive_cadence_range_s'] or [None, None]
            tables['clocks'].append({'rest_label_minutes': m, 'stream': kind, 'member': trace[kind+'_member'],
                                     'rows': s['rows'], 'time_first_s': s['time_first_s'], 'time_last_s': s['time_last_s'],
                                     'time_min_s': s['time_range_s'][0], 'time_max_s': s['time_range_s'][1],
                                     'zero_time_steps': s['zero_time_steps'], 'reverse_time_steps': s['reverse_time_steps'],
                                     'positive_time_steps': s['positive_time_steps'],
                                     'min_positive_cadence_s': cadence[0], 'max_positive_cadence_s': cadence[1]})
            for channel, limits in s['channels'].items():
                unit = 's' if channel == 'time_s' else 'A' if channel == 'current_A' else 'V'
                tables['channels'].append({'rest_label_minutes': m, 'stream': kind, 'channel': channel,
                                           'source_declared_unit': unit, 'minimum': limits['range'][0], 'maximum': limits['range'][1]})
        tables['pairing'].append({'rest_label_minutes': m, **trace['literal_pair']})
    raw = {}
    for name, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['gitt-thermal-'+name+'.csv'] = stream.getvalue().encode()
    source_receipt = record.load(SOURCE/'acquisition-browser.json')
    lineage = {'version': record.VERSION, 'scientific_pins': scientific,
               'original_freeze': {'path': 'successors/gitt-thermal-intake-v1/freeze.json', 'sha256': record.sha(SOURCE/'freeze.json')},
               'original_refusal': {'path': 'docs/results/2026/11-21/gitt-thermal-first.json', 'sha256': record.sha(OUT/'gitt-thermal-first.json')},
               'publisher_object': {'path': str((SOURCE/source_receipt['raw_path']).relative_to(OWNER)), 'sha256': source_receipt['body_sha256']},
               'publisher_receipt': {'path': str((SOURCE/'acquisition-browser.json').relative_to(OWNER)), 'sha256': record.sha(SOURCE/'acquisition-browser.json')},
               'old_electrical_tape': {'path': 'successors/gitt-recovery-v1/results/source-rows.csv.gz', 'sha256': record.sha(OWNER/'successors/gitt-recovery-v1/results/source-rows.csv.gz')},
               'thermal_tape': {'path': str((STAGE/d['thermal_table']['path']).relative_to(OWNER)), 'sha256': d['thermal_table']['gzip_sha256']},
               'units': d['units'], 'one_source_candidate_not_five_independent_specimens': True}
    summary = {'status': 'PASS', 'scientific_pins': scientific, 'counts': d['counts'],
               'source_rows': d['counts']['thermal_rows']+d['counts']['electrical_rows'],
               'numeric_cells': 3*(d['counts']['thermal_rows']+d['counts']['electrical_rows']),
               'thermal_clock_reversals': sum(t['thermal']['reverse_time_steps'] for t in d['traces']),
               'electrical_clock_reversals': sum(t['electrical']['reverse_time_steps'] for t in d['traces']),
               'units': d['units'], 'physical_clock_synchronization': False, 'physical_validation': False,
               'CSV': {name: {'sha256': hashlib.sha256(body).hexdigest(), 'rows': len(tables[name.removeprefix('gitt-thermal-').removesuffix('.csv')])} for name, body in raw.items()},
               'CSV_cells': sum(sum(len(row) for row in rows) for rows in tables.values()),
               'lineage_sha256': hashlib.sha256(record.encoded(lineage)).hexdigest()}
    return summary, raw, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, payloads, lineage = analyze()
    for name, value in [('gitt-thermal-analysis.json', summary), ('gitt-thermal-lineage.json', lineage)]:
        if args.check:
            assert (OUT/name).read_bytes() == record.encoded(value)
        else:
            record.write(OUT/name, value)
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({'status': 'PASS', 'source_rows': summary['source_rows'], 'CSV_cells': summary['CSV_cells']}).decode(), end='')
