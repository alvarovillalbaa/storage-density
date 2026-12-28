"""Complete implicit-wall,width and source-join presentation tables."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/interface-profile-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record

PINS = {'freeze.json': 'f8a9a633b4ceedf0910a6a01fa3a4a53c438e54aa4935a67090127e766e0124c',
    'results/study.json': '9475c612cb03b82dfc6a2f36818fd7ecc16841ed3c67224d631a73d6016369ca',
    'results/audit.json': 'fa079850cb774fd897f910ac33a510d0be218aca27cff7bf540a8b6064faffa5'}


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def out6(pair):
    lo, hi = map(Q, pair)
    n = 10**6
    values = [(lo*n).__floor__(), (hi*n).__ceil__()]
    return [('−' if x < 0 else '')+str(abs(x)//n)+'.'+str(abs(x)%n).zfill(6) for x in values]


def flatten(row):
    result = {}
    for key, value in row.items():
        if isinstance(value, list):
            assert len(value) == 2
            result[key+'_lo'], result[key+'_hi'] = value
        else:
            assert not isinstance(value, dict)
            result[key] = value
    return result


def analyze():
    record.checked(PINS['freeze.json'])
    assert all(record.sha(STAGE/n) == h for n, h in PINS.items())
    study = record.load(STAGE/'results/study.json')
    profiles = []
    catalogue = []
    for source in study['profiles']:
        row = flatten({k: v for k, v in source.items() if k != 'source_integrand_binding'})
        binding = source['source_integrand_binding']
        row.update(source_path='successors/surface-energy-v1/'+binding['path'],
            source_gzip_sha256=binding['gzip_sha256'], source_canonical_sha256=binding['canonical_sha256'])
        profiles.append(row)
        catalogue.append({'profile_id': source['profile_id'], 'binding': binding})
    views = []
    for source in study['source_views']:
        views.append({k: (';'.join(v) if isinstance(v, list) else v) for k, v in source.items()})
    tables = {'interface-profile-potentials.csv': profiles, 'interface-profile-widths.csv': [flatten(r) for r in study['widths']],
        'interface-profile-points.csv': [flatten(r) for r in study['points']], 'interface-profile-source-views.csv': views}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    summaries = [{'w': r['profile_id'], 'q': r['q'], 'width_over_epsilon_out6': out6(r['width_over_epsilon']),
        'width_over_sqrt_b_out6': out6(r['width_over_sqrt_b'])} for r in study['widths']]
    maxima = max((Q(r['width_over_epsilon'][1])-Q(r['width_over_epsilon'][0]))/Q(r['width_over_epsilon'][0]) for r in study['widths'])
    result = {'status': 'PASS', 'version': record.VERSION, 'pins': PINS, 'counts': study['counts'], 'width_summaries': summaries,
        'maximum_relative_width_enclosure': maxima,
        'profile_summaries': [{'w': r['w'], 'tail_length_over_epsilon_out6': out6(r['tail_length_over_epsilon']),
            'maximum_gradient_times_epsilon_out6': out6(r['maximum_gradient_times_epsilon'])} for r in study['profiles']],
        'all_quantile_widths_strictly_decrease_in_q': all(all(Q(a['width_over_epsilon'][0]) > Q(b['width_over_epsilon'][1])
            for a, b in zip([r for r in study['widths'] if r['profile_id'] == pid], [r for r in study['widths'] if r['profile_id'] == pid][1:]))
            for pid in [p['profile_id'] for p in study['profiles']]),
        'CSV': {name: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[name]),
            'cells': sum(len(r) for r in tables[name])} for name, raw in payloads.items()},
        'source_integrand_catalogue': {'version': 'en02/interface-profile/source-catalogue/1.0.0',
            'parent_pins': record.PINS, 'profile_bindings': catalogue, 'old_bodies_copied': False},
        'physical_validation': False, 'new_measurements': 0, 'finite_domain_optimizer_transferred': False,
        'material_ranking_claimed': False, 'native_admission': False}
    return result, payloads


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, files = analyze()
    files['interface-profile-source-catalogue.json'] = record.encoded(result['source_integrand_catalogue'])
    files['interface-profile-analysis.json'] = record.encoded(result)
    for name, raw in files.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({k: result[k] for k in ['status', 'counts', 'CSV', 'width_summaries']}).decode(), end='')
