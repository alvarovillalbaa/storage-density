"""Exclusive bulk-equilibrium capture and byte-exact replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
import time
import record
import model


def run(protocol, inputs, freeze):
    began = time.monotonic(); profiles = []; states = []; works = []; xs = model.compositions(inputs)
    for w in map(Q, inputs['interaction_w']):
        p = model.profile(w, protocol); profiles.append(p)
        states.extend(model.state(x, p) for x in xs)
        works.extend(model.work(a, b, p) for a, b in combinations(map(Q, inputs['work_anchor_compositions']), 2))
        if time.monotonic()-began > protocol['phase_wall_seconds']: raise ValueError('phase wall cap')
    counts = {'profiles': len(profiles), 'states': len(states), 'work_segments': len(works),
        'profile_statuses': dict(Counter(p['status'] for p in profiles)), 'equilibrium_locations': dict(Counter(s['location'] for s in states)),
        'homogeneous_curvature_signs': dict(Counter(s['curvature_status'] for s in states)),
        'gap_statuses': dict(Counter(s['gap_status'] for s in states)), 'work_change_statuses': dict(Counter(w['change_status'] for w in works)),
        'binodal_queries': sum(len(p['queries']) for p in profiles),
        'lever_endpoint_identities': sum(len(s['lever_endpoint_checks']) for s in states),
        'positive_gap_with_identical_zero_potential': sum(s['gap_status'] == 'POSITIVE' and s['homogeneous_mu'] == [0, 0] for s in states)}
    return {'version': record.VERSION, 'freeze_sha256': freeze, 'source_binding_sha256': record.sha(record.HERE/'source-binding.json'),
        'status': 'PASS', 'profiles': profiles, 'states': states, 'work': works, 'counts': counts,
        'new_measurements': 0, 'physical_chemistry_or_OCV_identified': False, 'physical_validation': False,
        'kinetics_or_hysteresis_modeled': False, 'full_cell_or_pack_energy_predicted': False, 'operating_authority': 'none'}


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True); p.add_argument('--study-sha256'); a = p.parse_args()
    protocol = record.checked(a.freeze_sha256); path = record.HERE/'results/study.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first study')
    if a.mode == 'replay' and record.sha(path) != a.study_sha256: raise ValueError('external study mismatch')
    result = run(protocol, record.load(record.HERE/'inputs.json'), a.freeze_sha256)
    if a.mode == 'capture': record.write(path, result)
    elif path.read_bytes() != record.encoded(result): raise ValueError('exact study replay')
    print({'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
