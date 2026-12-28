"""Exact reduced thermodynamic tables and outward summaries; no new solves."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/regular-solution-v1'
sys.path.insert(0, str(STAGE)); import record
FREEZE = '4d1e811df13be49d56d9dd68d63f1920b6a12dc69ab93d941e5cbd644bb5299f'
STUDY = 'ff48c44a5a90732f745f02b4dbd42c2797f1478540eb9e8ab0116b0d1ea49153'
AUDIT = '758832b3312691e5542b434a514bd23b8803275e4f8475c4097100da8cc6c633'


def display(q, upper=False, places=8):
    scale = 10**places; n = -((-q.numerator*scale)//q.denominator) if upper else q.numerator*scale//q.denominator
    sign = '-' if n < 0 else ''; n = abs(n)
    return sign+str(n//scale)+'.'+str(n%scale).zfill(places)


def csv_bytes(rows):
    f = io.StringIO(newline=''); w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return f.getvalue().encode()


def analyze():
    record.checked(FREEZE); assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s = record.load(STAGE/'results/study.json'); a = record.load(STAGE/'results/audit.json'); assert a['study_sha256'] == STUDY
    profiles = []; states = []; works = []
    for p in s['profiles']:
        selected = [row for row in s['states'] if row['w'] == p['w']]; bound = p['binodal']; minimum = p['minimum_certificate']
        row = {'w_exact': str(p['w']), 'status': p['status'], 'binodal_alpha_lower_exact': '' if bound is None else str(bound[0][0]),
            'binodal_alpha_upper_exact': '' if bound is None else str(bound[0][1]),
            'binodal_alpha_lower_out8': '' if bound is None else display(bound[0][0]), 'binodal_alpha_upper_out8': '' if bound is None else display(bound[0][1], upper=True),
            'binodal_beta_lower_out8': '' if bound is None else display(bound[1][0]), 'binodal_beta_upper_out8': '' if bound is None else display(bound[1][1], upper=True),
            'minimum_free_energy_lower_exact': '' if minimum is None else str(minimum['minimum_free_energy'][0]),
            'minimum_free_energy_upper_exact': '' if minimum is None else str(minimum['minimum_free_energy'][1]),
            'sampled_two_phase_states': sum(row['location'] == 'TWO_PHASE_LEVER_RULE' for row in selected),
            'sampled_positive_curvature_with_positive_gap': sum(row['curvature_status'] == 'POSITIVE' and row['gap_status'] == 'POSITIVE' for row in selected),
            'sampled_negative_curvature_states': sum(row['curvature_status'] == 'NEGATIVE' for row in selected), 'retained_root_queries': len(p['queries'])}
        profiles.append(row)
    for row in s['states']:
        flat = {'w_exact': str(row['w']), 'x_exact': str(row['x']), 'location': row['location'],
            'homogeneous_curvature_exact': str(row['homogeneous_curvature']), 'curvature_sign': row['curvature_status'], 'gap_status': row['gap_status']}
        for field in ['homogeneous_free_energy', 'equilibrium_free_energy', 'homogeneous_mu', 'equilibrium_mu', 'homogeneous_reduced_voltage', 'equilibrium_reduced_voltage', 'convexification_gap', 'alpha_fraction']:
            values = row[field]; flat[field+'_lower_exact'] = '' if values is None else str(values[0]); flat[field+'_upper_exact'] = '' if values is None else str(values[1])
        states.append(flat)
    for row in s['work']:
        flat = {'w_exact': str(row['w']), 'x1_exact': str(row['x1']), 'x2_exact': str(row['x2']), 'change_status': row['change_status']}
        for field in ['homogeneous_shape_work', 'equilibrium_shape_work', 'equilibrium_minus_homogeneous']:
            flat[field+'_lower_exact'], flat[field+'_upper_exact'] = map(str, row[field])
        works.append(flat)
    tables = {'regular-solution-profiles.csv': profiles, 'regular-solution-states.csv': states, 'regular-solution-work.csv': works}
    payloads = {n: csv_bytes(rows) for n, rows in tables.items()}
    result = {'version': record.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'study': STUDY, 'audit': AUDIT}, 'counts': s['counts'],
        'profile_display': profiles, 'positive_homogeneous_curvature_with_global_gap': sum(p['sampled_positive_curvature_with_positive_gap'] for p in profiles),
        'zero_full_window_shape_work': sum(w['x1'] == 0 and w['x2'] == 1 and w['homogeneous_shape_work'] == w['equilibrium_shape_work'] == [0, 0] for w in s['work']),
        'all_reduced_equilibrium_plateau_potentials_exact_zero': all(row['equilibrium_mu'] == row['equilibrium_reduced_voltage'] == [0, 0] for row in s['states'] if row['location'] == 'TWO_PHASE_LEVER_RULE'),
        'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[n])} for n, raw in payloads.items()},
        'new_measurements': 0, 'physical_validation': False, 'full_cell_or_pack_energy_predicted': False,
        'scope': 'Reduced bulk regular-solution equilibrium and reversible shape work;not material calibration,kinetic hysteresis,OCV/SOC identification or usable pack energy.'}
    return result, tables, payloads


def main():
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); a = p.parse_args(); result, tables, payloads = analyze()
    payloads['regular-solution-analysis.json'] = record.encoded(result)
    for n, raw in payloads.items():
        if a.check: assert (OUT/n).read_bytes() == raw, n
        else:
            with (OUT/n).open('xb') as f: f.write(raw)
    print({'status': 'PASS', 'tables': {n: len(rows) for n, rows in tables.items()}, 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows),
        'positive_curvature_global_gap_states': result['positive_homogeneous_curvature_with_global_gap']})


if __name__ == '__main__': main()
