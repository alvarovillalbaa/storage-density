"""Input-only excitation projections, without observed-voltage fitting."""

import math


def dot(a, b): return math.fsum(x * y for x, y in zip(a, b, strict=True))
def mean(values): return math.fsum(values) / len(values)


def eliminate_initial(rows, gain):
    gg = dot(gain, gain)
    if gg <= 0: raise ValueError('nonzero initial-state gain required')
    alpha = [dot(gain, [row[j] for row in rows]) / gg for j in range(len(rows[0]))]
    return [[x - g * a for x, a in zip(row, alpha)] for row, g in zip(rows, gain, strict=True)], alpha


def scalar_information(rows, gain):
    z = [row[-1] for row in rows]; reduced, alpha = eliminate_initial(rows, gain)
    known = math.sqrt(mean([value * value for value in z]))
    free = math.sqrt(mean([row[-1] ** 2 for row in reduced]))
    if known <= 0: raise ValueError('nonzero driven-state sensitivity required')
    return {'known_initial_RMS_V_per_ohm': known, 'free_initial_RMS_V_per_ohm': free,
            'retained_scalar_sensitivity': free / known, 'initial_compensation_A': alpha[-1]}


def qr_profile(blocks, rank_guard):
    dim = len(blocks[0][0]); vectors = [[] for _ in range(dim)]
    for rows in blocks:
        weight = 1 / math.sqrt(len(blocks) * len(rows))
        for row in rows:
            for j, value in enumerate(row): vectors[j].append(value * weight)
    lengths = [math.sqrt(dot(v, v)) for v in vectors[:-1]]
    active = [j for j, length in enumerate(lengths) if length > 0]
    Q = []; R = [[0.] * len(active) for _ in active]; diagonals = []
    for position, j in enumerate(active):
        v = [value / lengths[j] for value in vectors[j]]
        for _ in range(2):
            for k, q in enumerate(Q):
                coefficient = dot(q, v); R[k][position] += coefficient
                v = [a - coefficient * b for a, b in zip(v, q)]
        length = math.sqrt(dot(v, v))
        if length <= rank_guard: raise ArithmeticError('registered normalized QR rank guard')
        R[position][position] = length; diagonals.append(length); Q.append([value / length for value in v])
    rhs = [dot(q, vectors[-1]) for q in Q]; solution = [0.] * len(active)
    for j in reversed(range(len(active))):
        solution[j] = (rhs[j] - math.fsum(R[j][k] * solution[k] for k in range(j + 1, len(active)))) / R[j][j]
    compensation = [0.] * (dim - 1)
    for j, value in zip(active, solution): compensation[j] = value / lengths[j]
    residual = [z - math.fsum(vectors[j][k] * compensation[j] for j in active) for k, z in enumerate(vectors[-1])]
    normal = max((abs(dot(vectors[j], residual)) / lengths[j] for j in active), default=0.)
    return {'background_compensation_per_ohm': compensation, 'unobserved_background_columns': [j for j in range(dim - 1) if j not in active],
            'profile_RMS_V_per_ohm': math.sqrt(dot(residual, residual)), 'maximum_normalized_orthogonality_residual': normal,
            'minimum_normalized_QR_diagonal': min(diagonals, default=None)}


def profile_case(features, gains, card, beta, settings):
    if card not in ('known_zero', 'free_per_record'): raise ValueError('registered initial-state card required')
    blocks = []; alphas = []
    for rows, gain in zip(features, gains, strict=True):
        if card == 'free_per_record': block, alpha = eliminate_initial(rows, gain)
        else: block, alpha = rows, [0.] * len(rows[0])
        blocks.append(block); alphas.append(alpha)
    result = qr_profile(blocks, settings['primary_projection']['relative_rank_guard'])
    direction = [-value for value in result['background_compensation_per_ohm']] + [1.]
    initial_direction = [dot(alpha, direction) for alpha in alphas]
    direct = math.sqrt(mean([mean([dot(row, direction) ** 2 for row in rows]) for rows in blocks]))
    if abs(direct - result['profile_RMS_V_per_ohm']) > 1e-10: raise ArithmeticError('profile direct residual mismatch')
    if result['maximum_normalized_orthogonality_residual'] > settings['primary_projection']['orthogonality_guard']: raise ArithmeticError('profile orthogonality guard')
    witnesses = []
    for sign in (-1, 1):
        delta = sign * settings['signed_perturbation_fraction'] * beta[-1]
        candidate = [math.fsum([b, delta * d]) for b, d in zip(beta, direction)]
        rms = abs(delta) * direct; admitted = min(candidate) >= 0
        witnesses.append({'sign': sign, 'delta_Rp_ohm': delta, 'candidate_coefficients': candidate,
                          'minimum_candidate_coefficient': min(candidate), 'passive_coefficient_card_admitted': admitted,
                          'initial_polarization_compensation_V': [delta * value for value in initial_direction],
                          'model_voltage_difference_RMS_V': rms,
                          'within_authored_RMS_difference_budget': rms <= settings['authored_model_voltage_RMS_difference_budget_V'],
                          'admitted_parametric_nonseparation_witness': admitted and rms <= settings['authored_model_voltage_RMS_difference_budget_V']})
    result.update(initial_state_card=card, direction_per_ohm=direction, initial_polarization_direction_A=initial_direction, signed_witnesses=witnesses)
    return result
