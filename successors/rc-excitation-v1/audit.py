"""Separate Decimal80 feature and unscaled Gram projection; no new QR import."""

from decimal import Decimal as D, localcontext
import math

from common import VERSION, cell_inputs, coefficients, decimal_model, model


def number(value): return D.from_float(value) if type(value) is float else D(value)
def dot(a, b): return sum((x * y for x, y in zip(a, b, strict=True)), D(0))


def eliminate(rows, gains):
    gg = dot(gains, gains)
    if gg <= 0: raise ValueError('nonzero reference gain required')
    alpha = [sum((g * row[j] for g, row in zip(gains, rows)), D(0)) / gg for j in range(len(rows[0]))]
    return [[x - a * g for x, a in zip(row, alpha)] for row, g in zip(rows, gains)], alpha


def gram_projection(blocks):
    dim = len(blocks[0][0]); gram = [[D(0)] * dim for _ in range(dim)]
    for rows in blocks:
        weight = D(1) / (len(blocks) * len(rows))
        for row in rows:
            for j in range(dim):
                for k in range(j + 1): gram[j][k] += weight * row[j] * row[k]
    for j in range(dim):
        for k in range(j): gram[k][j] = gram[j][k]
    active = [j for j in range(dim - 1) if gram[j][j] > 0]
    sol = decimal_model.linear([[gram[j][k] for k in active] for j in active], [gram[j][-1] for j in active])
    c = [D(0)] * (dim - 1)
    for j, value in zip(active, sol): c[j] = value
    schur = gram[-1][-1] - sum((gram[j][-1] * c[j] for j in active), D(0))
    direct = sum((sum(((row[-1] - dot(row[:-1], c)) ** 2 for row in rows), D(0)) / len(rows) for rows in blocks), D(0)) / len(blocks)
    assert schur >= 0 and abs(schur - direct) <= D('1e-45')
    return c, direct.sqrt(), [j for j in range(dim - 1) if j not in active]


def audit(settings, report):
    assert report['status'] == 'PASS' and report['version'] == VERSION
    beta = list(map(number, coefficients())); assert list(map(float, beta)) == report['frozen_coefficients']
    atol = {k: D(str(v)) for k, v in settings['audit_tolerances'].items()}
    counts = {'feature_values_compared': 0, 'scalar_fields_compared': 0, 'projection_coefficients_compared': 0,
              'signed_witnesses_rebuilt': 0, 'unresolved_witness_signs': 0, 'profile_cases_reconstructed': 0}
    def compare(a, b, kind='scalar_absolute'):
        assert abs(number(a) - b) <= atol[kind], (a, str(b), kind)
    access = []; scalar_index = profile_index = 0
    with localcontext() as ctx:
        ctx.prec = 80
        for cell in settings['cells']:
            records = cell_inputs(cell, settings, access); features = []; gains = []
            for record in records:
                X, _ = decimal_model.features(record, settings['tau_s']); X = X[1:]
                g = [1 - (-(number(t) - number(record['t'][0])) / settings['tau_s']).exp() for t in record['t'][1:]]
                primary, _ = model.features(record['t'], record['i'], settings['tau_s'])
                for row, ref in zip(primary[1:], X):
                    for a, b in zip(row, ref): compare(a, b, 'feature_absolute'); counts['feature_values_compared'] += 1
                for t, value in zip(record['t'][1:], g):
                    compare(-math.expm1(-(t - record['t'][0]) / settings['tau_s']), value, 'feature_absolute'); counts['feature_values_compared'] += 1
                features.append(X); gains.append(g); reduced, alpha = eliminate(X, g)
                known = (sum((row[-1] ** 2 for row in X), D(0)) / len(X)).sqrt()
                free = (sum((row[-1] ** 2 for row in reduced), D(0)) / len(X)).sqrt()
                expected = {'known_initial_RMS_V_per_ohm': known, 'free_initial_RMS_V_per_ohm': free,
                            'retained_scalar_sensitivity': free / known, 'initial_compensation_A': alpha[-1]}
                row = report['scalar_rows'][scalar_index]; scalar_index += 1
                for key in ('cell_id', 'operation_index', 'discharge_index', 'voltage_time_sha256', 'current_time_sha256'): assert row[key] == record[key]
                assert row['status'] == 'PASS' and row['nonanchor_samples'] == len(X)
                for key, value in expected.items(): compare(row[key], value); counts['scalar_fields_compared'] += 1
            previous = None
            for card in settings['initial_state_cards']:
                blocks = []; alphas = []
                for X, g in zip(features, gains):
                    if card == 'free_per_record': block, alpha = eliminate(X, g)
                    else: block, alpha = X, [D(0)] * 10
                    blocks.append(block); alphas.append(alpha)
                c, rms, zero = gram_projection(blocks); d = [-x for x in c] + [D(1)]
                initial = [dot(alpha, d) for alpha in alphas]
                row = report['profiles'][profile_index]; profile_index += 1
                assert row['cell_id'] == cell and row['initial_state_card'] == card and row['status'] == 'PASS'
                assert row['records'] == len(records) and row['nonanchor_samples'] == sum(len(X) for X in features)
                assert row['unobserved_background_columns'] == zero
                for a, b in zip(row['background_compensation_per_ohm'], c): compare(a, b, 'projection_coefficient_absolute'); counts['projection_coefficients_compared'] += 1
                for a, b in zip(row['direction_per_ohm'], d): compare(a, b, 'projection_coefficient_absolute'); counts['projection_coefficients_compared'] += 1
                for a, b in zip(row['initial_polarization_direction_A'], initial): compare(a, b, 'projection_coefficient_absolute'); counts['projection_coefficients_compared'] += 1
                compare(row['profile_RMS_V_per_ohm'], rms); counts['scalar_fields_compared'] += 1
                retention = D(1) if previous is None else rms / previous
                compare(row['retained_profile_sensitivity_vs_known_initial'], retention); counts['scalar_fields_compared'] += 1
                if previous is not None: assert rms <= previous
                previous = rms
                for witness, sign in zip(row['signed_witnesses'], (-1, 1), strict=True):
                    assert witness['sign'] == sign
                    delta = sign * number(settings['signed_perturbation_fraction']) * beta[-1]
                    candidate = [b + delta * direction for b, direction in zip(beta, d)]; minimum = min(candidate); value = abs(delta) * rms
                    compare(witness['delta_Rp_ohm'], delta)
                    compare(witness['model_voltage_difference_RMS_V'], value)
                    compare(witness['minimum_candidate_coefficient'], minimum, 'projection_coefficient_absolute')
                    for a, b in zip(witness['candidate_coefficients'], candidate): compare(a, b, 'projection_coefficient_absolute')
                    for a, b in zip(witness['initial_polarization_compensation_V'], initial): compare(a, delta * b, 'projection_coefficient_absolute')
                    if abs(minimum) > atol['projection_coefficient_absolute'] or minimum == number(witness['minimum_candidate_coefficient']) == 0:
                        assert witness['passive_coefficient_card_admitted'] == (minimum >= 0)
                    else: counts['unresolved_witness_signs'] += 1
                    gap = value - number(settings['authored_model_voltage_RMS_difference_budget_V'])
                    if abs(gap) > atol['scalar_absolute']: assert witness['within_authored_RMS_difference_budget'] == (gap <= 0)
                    else: counts['unresolved_witness_signs'] += 1
                    assert witness['admitted_parametric_nonseparation_witness'] == (witness['passive_coefficient_card_admitted'] and witness['within_authored_RMS_difference_budget'])
                    counts['signed_witnesses_rebuilt'] += 1
                counts['profile_cases_reconstructed'] += 1
            print({'audit_cell': cell, 'record_cases': scalar_index, 'profile_cases': profile_index}, flush=True)
    assert scalar_index == 112 and profile_index == 8 and counts['signed_witnesses_rebuilt'] == 16
    assert access == report['source_access']
    return {'version': VERSION, 'status': 'PASS', **counts, 'record_cases_reconstructed': scalar_index,
            'imports_primary_QR_kernel': False, 'precision': 80, 'physical_parameters_identified': False,
            'shared_dependencies': ['MAT source decoder and bound current/time data', 'frozen parameter packet', 'written circuit and weighting definitions'],
            'primary_frozen_feature_kernel_reexecuted_for_comparison': True, 'formal_accumulated_error_enclosure': False, 'operating_authority': 'none'}
