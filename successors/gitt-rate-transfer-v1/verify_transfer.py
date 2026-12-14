"""Check training-file isolation and directed target certificates."""

from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys

SLOPE = Path(__file__).resolve().parent.parent / 'gitt-slope-range-v1'
sys.path.insert(0, str(SLOPE))
from projection_audit import audit_case, columns, feasible
from projection_source import cohort, history_bounds, need, reader
sys.path.pop(0)

sys.path.insert(0, str(SLOPE.parent / 'gitt-monotone-drift-v1.0.1'))
from monotone_audit import exclusion, independent_empty
sys.path.pop(0)


def check_calibration(p, families, rate_study, cards):
    required = {(label, row['budget_V'], family) for label in p['record_labels_minutes']
                for row in rate_study['rows'] for family in families}
    caps = {}
    for card in cards:
        held, residual, family = (card[k] for k in ('record', 'budget_V', 'family'))
        key = held, residual, family
        need(key in required and key not in caps, 'one calibration per record, residual and history')
        arm = families.index(family)
        training = [(row['rest_label_minutes'], row['pulse'], row['budget_V'],
                     Q(row['fits'][arm]['rate_upper_V_per_s']))
                    for row in rate_study['rows']
                    if row['rest_label_minutes'] != held and row['budget_V'] == residual]
        highest = max(row[3] for row in training)
        need(card['training_roles'] == len(training) and Q(card['cap_V_per_s']) == highest and
             {tuple(i) for i in card['maximizers']} == {r[:3] for r in training if r[3] == highest} and
             len(card['maximizers']) == sum(row[3] == highest for row in training), 'only other records set the cap')
        caps[key] = highest
    need(caps.keys() == required, 'calibration coverage')
    return caps


def width(card):
    low, high = card['endpoints']
    lower, upper = (Q(item['point_V_per_sqrt_s'][0]) for item in (low, high))
    minimum, maximum = (Q(item['outer_slope_V_per_sqrt_s']) for item in (low, high))
    return upper - lower, maximum - minimum


def check_width(fit, old):
    local, uncapped = old['projections']
    lo, hi = width(fit['projection'])
    possible, upper = width(uncapped)
    local_lo, local_hi = width(local)
    lower_gap = lo - local_hi
    need(fit['width_V_per_sqrt_s'] == [lo, hi] and 0 <= lo <= hi and
         fit['width_fraction_of_uncapped'] == [lo / upper, hi / possible] and
         fit['minimum_width_increase_vs_local_cap_V_per_sqrt_s'] == lower_gap and
         fit['prior_local_inner_width_V_per_sqrt_s'] == local_lo, 'verified directed width comparison')
    return hi < possible, lower_gap > 0


def verify_indeterminate(model, box, active, rest, clocks, ratios, budget, cap, fit):
    lo, hi = box
    a, b = map(Q, ratios)
    m, h = fit['outer_point']
    need(lo <= m <= hi and a * m <= h <= b * m, 'outer point in admitted domain')
    coords = columns(active, rest, clocks, model['proof_bits'])
    branches = {'active': active, 'rest': rest}
    for name, branch in branches.items():
        widened = [((xx[1], xx[0]), (yy[1], yy[0])) for xx, yy in coords[name]]
        bound = cap if name == 'active' else None
        need(feasible(branch.samples, widened, budget, (m, h), bound), 'outer point satisfies all rows')
    rows = [(-1, 0, -lo), (1, 0, hi), (a, -1, 0), (-b, 1, 0)]
    supports = fit['inner_supports']
    need(1 <= len(supports) <= 3 and len({tuple(x) for x in supports}) == len(supports),
         'short inner exclusion')
    for name, i, j in supports:
        branch = branches[name]
        need(0 <= i < len(branch.samples) and 0 <= j < len(branch.samples), 'inner support indices')
        t1, v1 = branch.samples[i][1:]
        t2, v2 = branch.samples[j][1:]
        time = max(t1 - t2, Q(0)) if name == 'active' else Q(0)
        x, y = (last[1] - first[0] for first, last in zip(coords[name][i], coords[name][j], strict=True))
        rows.append((x, y, v1 - v2 + 2 * budget + cap * time))
    need(independent_empty(rows), 'inner system independently infeasible')


def audit(p, history, study):
    slope_protocol, model, rate_study, slope_study = history
    families = slope_protocol['families']
    caps = check_calibration(p, families, rate_study, study['calibrations'])
    _, _, source_audit = reader.parent_modules()
    statuses = ('COMPATIBLE', 'EXCLUDED', 'INDETERMINATE')
    overall = Counter({name: 0 for name in (*statuses, 'roles', 'decisions',
                                           'certified_narrower_than_uncapped', 'certified_wider_than_local_cap')})
    stratum = Counter()
    samples = 0
    for data, old, row in zip(cohort(model, rate_study, independent=True),
                              slope_study['rows'], study['rows'], strict=True):
        meta, support, active, rest, clocks, rate = data
        need(all(meta[k] == old[k] == row[k] for k in ('rest_label_minutes', 'pulse', 'budget_V')),
             'same raw-source case')
        overall['decisions'] += 1
        budget = Q(meta['budget_V'])
        max_ratio = Q(model['history_multiplier_intervals'][-1][-1])
        lower, upper = history_bounds(rest, support, budget, max_ratio, clocks, model['audit_bits'])
        box = (-upper, -lower)
        compatible = []
        for family, fit, prior, earlier in zip(families, row['families'], rate['fits'], old['families'], strict=True):
            status = fit['status']
            cap = caps[row['rest_label_minutes'], row['budget_V'], family]
            ratios = prior['ratios']
            need(fit['family'] == family == earlier['family'] and Q(fit['cap_V_per_s']) == cap and
                 earlier['ratios'] == ratios and status in statuses, 'unchanged target inputs and transferred cap')
            if status == 'COMPATIBLE':
                projection = fit['projection']
                need(projection['rate_cap_V_per_s'] == cap, 'witness uses registered cap')
                narrower, wider = check_width(fit, earlier)
                overall['certified_narrower_than_uncapped'] += narrower
                overall['certified_wider_than_local_cap'] += wider
                compatible.append({'ratios': ratios, 'projections': [projection]})
            elif status == 'EXCLUDED':
                exclusion(active, rest, clocks, budget, box, ratios, fit['outer_supports'],
                          cap, source_audit, model['proof_bits'])
            else:
                verify_indeterminate(model, box, active, rest, clocks, ratios, budget, cap, fit)
            overall[status] += 1
            overall['roles'] += 1
            stratum[(row['rest_label_minutes'], row['budget_V'], family, status)] += 1
        if compatible:
            samples += audit_case(model, slope_protocol, support, active, rest, clocks, budget, compatible)
    need(dict(overall) == study['counts'] and overall['roles'] == p['roles'], 'audited complete result counts')
    return {'status': 'PASS', 'freeze_sha256': study['freeze_sha256'], 'counts': dict(overall),
            'calibrations_reopened': len(caps), 'independent_outer_exclusions': overall['EXCLUDED'],
            'independent_slope_endpoints': 2 * overall['COMPATIBLE'], 'independent_sample_checks': samples,
            'results_by_record_budget_and_history': [
                [label, budget, arm, status, number]
                for (label, budget, arm, status), number in sorted(stratum.items())
            ]}
