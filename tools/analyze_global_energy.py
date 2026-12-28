"""Complete v1 block and v1.0.1 moment-bound presentation,with outward displays."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/global-energy-v1'
REFINEMENT = STAGE / 'analytic-refinement-v1.0.1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(REFINEMENT))
import record
import refine
FREEZE = '004ff4de4b00c213108c15a3483a985a367faa90cbd0a5b6d84e18c18ac0bfa7'
STUDY = 'dd467f5a48baec607494ea05e7ad2d945deb1f6207b80dcb571ac89494140025'
AUDIT = '500b3cd586323922fd696767f763dd2aa567deda702cc5f26d3db30f5eb91260'
REFINE_FREEZE = '3a4e6e85a90090336f3f8d8fd0628bd3b8c91052ecabd6521e92749ccde57e55'
REFINE_STUDY = '358c8e47184d4a4540fa77182be8451414036c6a9b7467b8bbc000b5559d3a4d'
REFINE_AUDIT = '7cb96af340b89290b80e8d06b47cc6659ecd716f0b951e26dd2875356d8a58f2'


def display(value):
    value = F(value); scale = 10**12
    def shown(n):
        return ('-' if n < 0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(12)
    return [shown((value*scale).__floor__()), shown((value*scale).__ceil__())]


def analyze():
    record.checked(FREEZE); refine.checked(REFINE_FREEZE)
    for path, pin in [(STAGE / 'results/study.json', STUDY), (STAGE / 'results/audit.json', AUDIT),
                      (REFINEMENT / 'results/study.json', REFINE_STUDY), (REFINEMENT / 'results/audit.json', REFINE_AUDIT)]:
        assert record.sha(path) == pin
    base = record.load(STAGE / 'results/study.json'); final = record.load(REFINEMENT / 'results/study.json')
    assert record.load(STAGE / 'results/audit.json')['status'] == record.load(REFINEMENT / 'results/audit.json')['status'] == 'PASS'
    profiles, relaxations, nodes, levels, certificates, shown = [], [], [], [], [], []
    for p in final['profiles']:
        row = {k: p[k] for k in ['id', 'w', 'delta', 'block_lower_energy', 'global_lower_energy', 'best_admissible_upper_energy',
            'profile_suboptimality_gap_upper', 'global_energy_bracket_width', 'improved_over_block', 'fundamental_global_minimum_status']}
        row.update(b_lo=p['b_interval'][0], b_hi=p['b_interval'][1], profile_energy_lo=p['parent_profile_energy_interval'][0], profile_energy_hi=p['parent_profile_energy_interval'][1])
        row.update(global_lower_outward=display(p['global_lower_energy'])[0], admissible_upper_outward=display(p['best_admissible_upper_energy'])[1],
                   gap_upper_outward=display(p['profile_suboptimality_gap_upper'])[1], block_lower_outward=display(p['block_lower_energy'])[0])
        profiles.append(row); shown.append({k: row[k] for k in ['id', 'w', 'delta', 'global_lower_outward', 'admissible_upper_outward', 'gap_upper_outward', 'block_lower_outward']})
    for r in base['rows']:
        relaxations.append({k: r[k] for k in ['id', 'parent_id', 'w', 'blocks', 'bins', 'status', 'pair_lower_integer', 'lower_integer', 'global_lower_energy', 'terminal_states']})
        for j, value in enumerate(r['node_lower_integers']):
            nodes.append({'row_id': r['id'], 'bin': j, 'node_lower_integer': value})
        levels += [{'row_id': r['id'], **level} for level in r['levels']]
    for c in final['certificates']:
        certificates.append({'parent_id': c['parent_id'], 'degree': c['degree'], 'linear_coefficient': c['linear_coefficient'], 'status': c['status'],
            'variance_lo': c['variance_bracket'][0], 'variance_hi': c['variance_bracket'][1],
            'polynomial_min_lo': c['polynomial_minimum_enclosure'][0], 'polynomial_min_hi': c['polynomial_minimum_enclosure'][1]})
    tables = {'global-energy-profiles.csv': profiles, 'global-energy-blocks.csv': relaxations,
        'global-energy-node-costs.csv': nodes, 'global-energy-levels.csv': levels, 'global-energy-moments.csv': certificates,
        'global-energy-source-refusals.csv': base['source_family_refusals']}
    raw = {}
    for name, rows in tables.items():
        stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); raw[name] = stream.getvalue().encode()
    result = {'status': 'PASS', 'version': 'en02/global-energy/1.0.1', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'refinement_freeze_sha256': REFINE_FREEZE, 'refinement_study_sha256': REFINE_STUDY, 'refinement_audit_sha256': REFINE_AUDIT,
        'block_summary': base['summary'], 'refinement_summary': final['summary'], 'profile_displays': shown,
        'maximum_gap_upper_exact': str(max(F(p['profile_suboptimality_gap_upper']) for p in final['profiles'])),
        'maximum_gap_upper_outward': display(max(F(p['profile_suboptimality_gap_upper']) for p in final['profiles']))[1],
        'profiles_gap_below_one_millionth': sum(F(p['profile_suboptimality_gap_upper']) < F(1, 10**6) for p in final['profiles']),
        'all_exact_global_statuses_undetermined': all(p['fundamental_global_minimum_status'] == 'NOT_DETERMINED' for p in final['profiles']),
        'CSV_rows': {k: len(v) for k, v in tables.items()}, 'CSV_sha256': {k: hashlib.sha256(v).hexdigest() for k, v in raw.items()},
        'parent_numerical_indeterminacies_preserved': 6, 'limits': final['limits'], 'physical_validation': False, 'new_measurements': 0}
    return result, tables, raw


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); a = p.parse_args(); result, tables, raw = analyze()
    for name, data in raw.items():
        if a.check:
            assert (OUT / name).read_bytes() == data
        else:
            with (OUT / name).open('xb') as stream:
                stream.write(data)
    target = OUT / 'global-energy-analysis.json'
    if a.check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'CSV_rows': result['CSV_rows'], 'maximum_gap_upper_outward': result['maximum_gap_upper_outward'],
           'profiles_gap_below_one_millionth': result['profiles_gap_below_one_millionth']})
