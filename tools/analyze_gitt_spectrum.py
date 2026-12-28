"""Complete GITT source/case/mode/screen tables and transitive proposal lineage."""
import argparse
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-spectrum-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

def pins():
    result = record.load(OUT/'gitt-spectrum-pins.json')
    assert set(result) == {'freeze.json', 'results/study.json', 'results/audit.json'}
    for n, h in result.items():
        assert record.sha(STAGE/n) == h
    record.checked(result['freeze.json'])
    return result

def completion():
    child = STAGE/'continuum-v1.0.1'
    scientific = record.load(OUT/'gitt-spectrum-continuum-pins.json')
    for n, h in scientific.items():
        assert record.sha(child/n) == h
    freeze = record.load(child/'freeze.json')
    for n, h in freeze['files_sha256'].items():
        assert record.sha(child/n) == h
    d, a = record.load(child/'results/study.json'), record.load(child/'results/audit.json')
    assert d['status'] == a['status'] == 'PASS' and a['study_sha256'] == scientific['results/study.json']
    return scientific, d

def outward(q):
    x = F(q)*10**9
    def fixed(n):
        return ('-' if n < 0 else '')+f'{abs(n)//10**9}.{abs(n)%10**9:09d}'
    return [fixed(x.__floor__()), fixed(x.__ceil__())]

def analyze():
    scientific = pins()
    completed_pins, completed = completion()
    d = record.load(STAGE/'results/study.json')
    tables = {'sources': d['source_traces'], 'cases': [], 'rounds': [], 'modes': [], 'screens': d['screens']}
    tables['continuum'] = [{'run_id': c['run_id'], 'orientation': c['orientation'], 'error_lower_V': c['uniform_error_bounds_V'][0],
                            'finite_error_upper_V': c['uniform_error_bounds_V'][1], 'selected_proof_round': c['selected_proof_round'], 'status': c['status']}
                           for c in completed['cases']]
    final_screens = []
    all_rate = {c['run_id']: c for c in completed['cases']}
    for screen in d['screens']:
        c = all_rate.get(screen['run_id']) if screen['orientation'] == 1 else None
        status = screen['status']
        if c is not None and F(c['uniform_error_bounds_V'][0]) > F(screen['allowance_V']) and status != 'REFUTED_BY_GLOBAL_SHAPE':
            status = 'REFUTED_ALL_POSITIVE_RATES'
        final_screens.append({**screen, 'completed_status': status})
    tables['completed_screens'] = final_screens
    lineage = {'version': 'en02/gitt-spectrum/lineage/1.0.1', 'scientific_pins': scientific, 'continuum_pins': completed_pins, 'parent_pins': record.PINS,
               'source_table': {'path': 'successors/gitt-recovery-v1/results/source-rows.csv.gz',
                                'sha256': record.sha(OWNER/'successors/gitt-recovery-v1/results/source-rows.csv.gz')},
               'predictions': d['predictions'], 'proposals': [], 'units': d['units'],
               'source_profiles_are_independent_specimens': False}
    upper_values = []
    for c in d['cases']:
        lo, hi = outward(c['uniform_error_upper_V'])
        tables['cases'].append({'run_id': c['run_id'], 'orientation': c['orientation'], 'source_points': c['source_points'],
                                'parent_shape_lower_V': c['parent_shape_lower_V'], 'finite_spectrum_error_upper_V': c['uniform_error_upper_V'],
                                'upper_display_lower_V': lo, 'upper_display_upper_V': hi, 'selected_round': c['selected_round'], 'status': c['status']})
        upper_values.append(F(c['uniform_error_upper_V']))
        for r in c['rounds']:
            primal = r['primal']
            tables['rounds'].append({'run_id': c['run_id'], 'orientation': c['orientation'], 'round': r['round'],
                                     'proposal_path': r['proposal_binding']['path'], 'proposal_sha256': r['proposal_binding']['sha256'],
                                     'finite_modes': len(primal['finite_modes']), 'source_points_checked': primal['source_points_checked'],
                                     'full_point_error_upper_V': primal['full_point_error_upper_V'], 'worst_source_index': primal['worst_source_index'],
                                     'prediction_enclosure_sha256': primal['prediction_enclosure_sha256']})
            lineage['proposals'].append({'run_id': c['run_id'], 'orientation': c['orientation'], 'round': r['round'], **r['proposal_binding']})
            tables['modes'] += [{'run_id': c['run_id'], 'orientation': c['orientation'], 'round': r['round'], 'mode': i, **m}
                               for i, m in enumerate(primal['finite_modes'])]
    raw = {}
    for name, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['gitt-spectrum-'+name+'.csv'] = stream.getvalue().encode()
    from collections import Counter
    summary = {'status': 'PASS', 'scientific_pins': scientific, 'continuum_pins': completed_pins,
                'counts': d['counts'], 'continuum_counts': completed['counts'],
                'completed_screen_statuses': dict(sorted(Counter(s['completed_status'] for s in final_screens).items())),
                'finite_primal_error_upper_range_V': [str(min(upper_values)), str(max(upper_values))],
                'finite_primal_error_upper_range_displays_V': [outward(min(upper_values)), outward(max(upper_values))],
                'all_rates_strictly_positive_finite': True, 'global_minimax_optimum_claimed': False, 'physical_validation': False,
                'CSV_sha256': {n: record.hashlib.sha256(body).hexdigest() for n, body in raw.items()},
                'CSV_rows': {'gitt-spectrum-'+n+'.csv': len(rows) for n, rows in tables.items()},
                'CSV_cells': sum(len(rows)*len(rows[0]) for rows in tables.values()),
                'lineage_sha256': record.digest(lineage)}
    return summary, raw, lineage

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, payloads, lineage = analyze()
    for n, value in [('gitt-spectrum-analysis.json', summary), ('gitt-spectrum-lineage.json', lineage)]:
        if args.check:
            assert (OUT/n).read_bytes() == record.encoded(value)
        else:
            record.write(OUT/n, value)
    for n, raw in payloads.items():
        if args.check:
            assert (OUT/n).read_bytes() == raw
        else:
            with (OUT/n).open('xb') as f:
                f.write(raw)
    print(record.encoded({'status': 'PASS', 'counts': summary['counts'], 'CSV_rows': summary['CSV_rows'], 'CSV_cells': summary['CSV_cells']}).decode(), end='')
