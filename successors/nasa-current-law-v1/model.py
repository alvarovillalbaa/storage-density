"""Estimate two nonnegative heat-input coefficients for a fixed thermal response."""

from math import fsum, sqrt


def design(record, tau, scale):
    excess = record.temperature[0] - record.ambient
    first = second = 0.0
    for left, right, i in zip(record.time[:-1], record.time[1:], record.current[:-1], strict=True):
        elapsed = right - left
        denominator = 1 + elapsed / tau
        u = abs(i) / scale
        excess /= denominator
        first = (first + elapsed * u) / denominator
        second = (second + elapsed * u * u) / denominator
        yield record.ambient + excess, first, second


def statistics(rows, temperatures):
    terms = []
    for (base, x, y), target in zip(rows, temperatures[1:], strict=True):
        z = target - base
        terms.append((x*x, x*y, y*y, x*z, y*z, z*z))
    return tuple(fsum(column) / len(terms) for column in zip(*terms, strict=True))


def calibrate(terms, minimum):
    xx, xy, yy, xz, yz, zz = (fsum(column) / len(terms) for column in zip(*terms, strict=True))
    product = xx * yy
    determinant = fsum((product, -xy * xy))
    relative = max(0.0, determinant / product) if product else 0.0
    square = (0.0, max(0.0, yz / yy) if yy else 0.0)
    magnitude = (max(0.0, xz / xx) if xx else 0.0, 0.0)

    def candidate(a, b, boundary):
        error = fsum((zz, a*a*xx, 2*a*b*xy, b*b*yy, -2*a*xz, -2*b*yz))
        return {'magnitude_K_per_s': a, 'square_K_per_s': b, 'training_macro_MSE_K2': max(0.0, error),
                'location': boundary}

    arms = {'square': candidate(*square, 'square'), 'magnitude': candidate(*magnitude, 'magnitude')}
    candidates = list(arms.values())
    if relative > minimum:
        a = (xz * yy - yz * xy) / determinant
        b = (yz * xx - xz * xy) / determinant
        if a > 0 and b > 0:
            candidates.append(candidate(a, b, 'interior'))
    arms['nonnegative_mix'] = min(candidates, key=lambda card: card['training_macro_MSE_K2'])
    return relative, arms


def score(records, designs, card):
    a, b = card['magnitude_K_per_s'], card['square_K_per_s']
    outcomes = []
    for record, rows in zip(records, designs, strict=True):
        errors = [base + a*x + b*y - truth for (base, x, y), truth
                  in zip(rows, record.temperature[1:], strict=True)]
        outcomes.append({'operation': record.operation, 'nonanchor_count': len(errors),
                         'MSE_K2': fsum(r*r for r in errors) / len(errors), 'maximum_abs_K': max(map(abs, errors)),
                         'final_signed_K': errors[-1]})
    return {'records': outcomes, 'macro_RMSE_K': sqrt(fsum(r['MSE_K2'] for r in outcomes) / len(outcomes)),
            'maximum_abs_K': max(r['maximum_abs_K'] for r in outcomes)}
