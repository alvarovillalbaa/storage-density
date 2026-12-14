"""Exclusive source-sealed capture of exposed two-phase stationary candidates."""
import argparse
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/phase-equilibrium/1.0.1'
FILES = ('README.md', 'reference.md', 'protocol.json', 'source-contract.json',
         'development.json', 'flash.py', 'helmholtz_minimum.py', 'audit.py',
         'study.py', 'tests/unit/test_flash.py', 'deviation.md')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    def convert(x):
        if isinstance(x, D):
            return '0' if x == 0 else format(x, '.60E')
        if isinstance(x, dict):
            return {k: convert(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj), indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def load(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    def refuse(value):
        raise ValueError('nonfinite JSON:' + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=refuse)


def exclusive(path, obj):
    raw = encoded(obj)
    if len(raw) > 8388608:
        raise ValueError('bounded report exceeded;first claim preserved')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
    return sha(raw)


def sources():
    contract = load((HERE / 'source-contract.json').read_bytes())
    for rel, binding in contract['files'].items():
        q = Path(rel)
        if q.is_absolute() or '..' in q.parts or not q.parts or q.parts[0] != 'successors':
            raise ValueError('unconfined source path')
        q = (OWNER / q).resolve()
        if not q.is_relative_to(OWNER):
            raise ValueError('source escape')
        raw = q.read_bytes()
        if sha(raw) != binding['sha256'] or len(raw) != binding['bytes']:
            raise ValueError('source drift:' + rel)
    prior_path = OWNER / 'successors/phase-witness-v1/results/study.json'
    prior = load(prior_path.read_bytes())
    audit = load((prior_path.parent / 'independent.json').read_bytes())
    if audit['status'] != 'PASS' or audit['study_sha256'] != sha(prior_path.read_bytes()):
        raise ValueError('prior witness audit does not bind input')
    return (load((OWNER / 'successors/cubic-gas-thermodynamics-v1/parameters.json').read_bytes()),
            load((HERE / 'protocol.json').read_bytes()), prior)


def checked(digest):
    raw = (HERE / 'freeze.json').read_bytes()
    if sha(raw) != digest:
        raise ValueError('external freeze digest differs')
    freeze = load(raw)
    if freeze['version'] != VERSION or set(freeze['files']) != set(FILES):
        raise ValueError('frozen closure differs')
    for rel, h in freeze['files'].items():
        if sha((HERE / rel).read_bytes()) != h:
            raise ValueError('frozen source drift:' + rel)
    return sources()


def selected(prior):
    return [row for row in prior['screens'] if row['status'] == 'LOWER_G_SPLIT_WITNESS']


def interactions():
    parent = load((OWNER / 'successors/phase-witness-v1/protocol.json').read_bytes())
    out = {}
    for row in parent['interaction_scenarios']:
        k = [['0'] * 3 for _ in range(3)]
        if row['pair'] is not None:
            i, j = row['pair']
            k[i][j] = k[j][i] = row['kij']
        out[row['id']] = k
    return out


def grid(protocol, candidate):
    import flash
    den = protocol['diagnostics']['simplex_denominator']
    qs = [tuple(F(v, den) for v in (i, j, den-i-j)) for i in range(den+1) for j in range(den+1-i)]
    qs.extend(tuple(map(F, q)) for q in [('1','0','0'), ('0','1','0'), ('0','0','1'), ('1/3',)*3])
    qs.extend(tuple(map(F, flash.phase.recipe(e))) for e in ['0.01','0.1','0.5','0.9','0.99'])
    qs.extend(tuple(map(F, candidate[name]['composition_exact'])) for name in ['liquid', 'vapor'])
    return list(dict.fromkeys(qs))


def build(digest):
    import flash
    card, protocol, prior = checked(digest)
    variants = interactions()
    rows, cache = [], {}
    for source in selected(prior):
        case = source['case']
        try:
            with localcontext(flash.context()):
                T, P, key = case['temperature_K'], case['pressure_Pa'], case['interaction_id']
                candidate = flash.solve(T, P, case['composition'], card, variants[key])
                old = prior['states'][source['reference_state_id']]['point']
                oldG = D(old['roots'][old['selected_index']]['mixing_G_over_RT'])
                delta = candidate['G_mix_over_RT_per_mol_feed'] - oldG
                x = list(map(F, candidate['liquid']['composition_exact']))
                L = candidate['liquid']['roots'][candidate['liquid_root_index']]
                mu = [flash.dec(v).ln() + phi for v, phi in zip(x, L['ln_phi'])]
                trials = []
                for q in grid(protocol, candidate):
                    identity = (T, P, key, q)
                    if identity not in cache:
                        cache[identity] = flash.phase.state(T, P, list(map(str, q)), card, variants[key])
                    point = cache[identity]
                    plane = sum((flash.dec(v) * w for v, w in zip(q, mu)), D(0))
                    roots = [{'Z': r['Z'], 'mechanically_stable': r['mechanically_stable'],
                              'TPD_over_RT': r['mixing_G_over_RT'] - plane} for r in point['roots']]
                    trials.append({'composition_exact': list(map(str, q)), 'roots': roots})
                minimum = min(r['TPD_over_RT'] for t in trials for r in t['roots'] if r['mechanically_stable'])
                rows.append({'case': case, 'candidate': candidate, 'delta_G_from_prior_homogeneous_over_RT': delta,
                             'diagnostic_trials': trials, 'minimum_sampled_common_plane_TPD_over_RT': minimum,
                             'status': 'STATIONARY_WITH_ADDITIONAL_GRID_INSTABILITY_WITNESS' if minimum < -D('1e-12') else 'TWO_PHASE_STATIONARY_FINITE_GRID_UNCERTIFIED'})
        except Exception as exc:
            rows.append({'case': case, 'retained_failure': type(exc).__name__ + ':' + str(exc)})
    checked(digest)
    return {'version': VERSION, 'freeze_sha256': digest,
            'source_contract_sha256': sha((HERE / 'source-contract.json').read_bytes()),
            'exposed_input_screens': len(selected(prior)), 'cases': rows,
            'global_phase_stability_certified': False, 'global_minimum_or_uniqueness_proved': False,
            'reaction_equilibrium_imposed': False, 'empirical_validation': False,
            'control_authority': 'none', 'proof_limits': protocol['proof_limits'],
            'units': {'amounts': 'exact mol per one-mol feed', 'phase_fraction': 'molar fraction',
                      'G_and_TPD': 'dimensionless per RT per mol feed', 'chemical_potentials': 'dimensionless per RT'}}


def audit(digest, study_sha):
    import audit as independent
    card, protocol, prior = checked(digest)
    raw = (HERE / 'results/study.json').read_bytes()
    if sha(raw) != study_sha:
        raise ValueError('external first study digest differs')
    report = load(raw)
    if report['version'] != VERSION or report['freeze_sha256'] != digest or report['source_contract_sha256'] != sha((HERE / 'source-contract.json').read_bytes()):
        raise ValueError('study identity differs')
    out = independent.check(report, card, protocol, prior)
    checked(digest)
    return {'version': VERSION, 'freeze_sha256': digest, 'study_sha256': study_sha, **out}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['seal','capture','audit','replay','audit-replay'])
    for name in ['freeze','study','audit']:
        p.add_argument('--'+name+'-sha256')
    a = p.parse_args()
    if a.action == 'seal':
        if (HERE / 'results').exists():
            raise ValueError('first claim exists;cannot seal')
        sources()
        print(exclusive(HERE / 'freeze.json', {'version': VERSION, 'files': {n: sha((HERE/n).read_bytes()) for n in FILES}}))
    elif a.action in ['capture', 'audit']:
        checked(a.freeze_sha256)
        exclusive(HERE / ('results/first-attempt.json' if a.action == 'capture' else 'results/first-audit-attempt.json'),
                  {'action': a.action, 'freeze_sha256': a.freeze_sha256, 'study_sha256': a.study_sha256})
        out = build(a.freeze_sha256) if a.action == 'capture' else audit(a.freeze_sha256, a.study_sha256)
        print(exclusive(HERE / ('results/study.json' if a.action == 'capture' else 'results/independent.json'), out))
        return int(a.action == 'audit' and out['status'] != 'PASS')
    else:
        raw = (HERE / ('results/study.json' if a.action == 'replay' else 'results/independent.json')).read_bytes()
        if sha(raw) != (a.study_sha256 if a.action == 'replay' else a.audit_sha256):
            raise ValueError('first output digest differs')
        out = build(a.freeze_sha256) if a.action == 'replay' else audit(a.freeze_sha256, a.study_sha256)
        if raw != encoded(out):
            raise ValueError('exact replay differs')
        print('PASS exact ' + a.action + ' bytes ' + sha(raw))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
