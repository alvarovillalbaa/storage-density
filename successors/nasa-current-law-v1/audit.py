"""Rebuild weighted moments and check predictions with Decimal arithmetic."""

from decimal import Decimal as D, localcontext
from itertools import islice


def check(condition, context):
    if not condition:
        raise ValueError(context)


def moment(record, lifetime, scale):
    initial = D(record.temperature[0])
    ambient = D(record.ambient)
    state, first, second = initial, D(0), D(0)
    totals = [D(0)] * 6
    for k, reading in enumerate(islice(record.temperature, 1, None), 1):
        dt = D(record.time[k]) - D(record.time[k - 1])
        decay = lifetime / (lifetime + dt)
        u = abs(D(record.current[k - 1])) / scale
        state = ambient + (state - ambient) * decay
        first = first * decay + decay * dt * u
        second = second * decay + decay * dt * u**2
        target = D(reading) - state
        for j, value in enumerate((first**2, first*second, second**2, first*target, second*target, target**2)):
            totals[j] += value
    return [total / (len(record.time) - 1) for total in totals]


def close(value, expected, tolerance, context):
    observed = D(value)
    difference = abs(observed - expected)
    check(difference <= tolerance * (1 + abs(expected)), context)


def optimality(row, stats, minimum, tolerance):
    xx, xy, yy, xz, yz, zz = stats
    normalized = (xx*yy - xy*xy) / (xx*yy) if xx and yy else D(0)
    close(row['relative_gram_determinant'], max(D(0), normalized), tolerance, 'independent Gram determinant')
    fits = row['fits']
    first = max(D(0), xz / xx) if xx else D(0)
    second = max(D(0), yz / yy) if yy else D(0)
    for name, (a, b) in {'magnitude': (first, D(0)), 'square': (D(0), second)}.items():
        close(fits[name]['magnitude_K_per_s'], a, tolerance, 'independent one-axis magnitude coefficient')
        close(fits[name]['square_K_per_s'], b, tolerance, 'independent one-axis square coefficient')
    for card in fits.values():
        a = D(card['magnitude_K_per_s'])
        b = D(card['square_K_per_s'])
        check(a >= 0 and b >= 0, 'feasible nonnegative coefficients')
        loss = zz + a*a*xx + 2*a*b*xy + b*b*yy - 2*a*xz - 2*b*yz
        close(card['training_macro_MSE_K2'], loss, tolerance, 'independent training objective')
    mixed = fits['nonnegative_mix']
    if normalized <= minimum:
        check(mixed == min((fits['square'], fits['magnitude']), key=lambda x: x['training_macro_MSE_K2']),
              'degenerate fit chooses one feasible boundary')
        return
    a = D(mixed['magnitude_K_per_s'])
    b = D(mixed['square_K_per_s'])
    for used, gradient, scale in ((a, a*xx + b*xy - xz, xz), (b, a*xy + b*yy - yz, yz)):
        bound = tolerance * (1 + abs(scale))
        check(gradient >= -bound and (not used or abs(gradient) <= bound), 'nonnegative optimality conditions')


def prediction(record, row, scale):
    tau = D(row['tau_s'])
    ambient = D(record.ambient)
    state = [D(record.temperature[0])] * len(row['fits'])
    terms = [(D(fit['magnitude_K_per_s']), D(fit['square_K_per_s'])) for fit in row['fits'].values()]
    accumulated = [[D(0)] * 3 for _ in terms]
    for k in range(1, len(record.time)):
        dt = D(record.time[k]) - D(record.time[k - 1])
        ratio = dt / tau
        current = abs(D(record.current[k - 1])) / scale
        for j, (a, b) in enumerate(terms):
            heat = current * (a + b * current)
            state[j] = (state[j] + ratio * ambient + dt * heat) / (1 + ratio)
            error = state[j] - D(record.temperature[k])
            values = accumulated[j]
            values[0] += error**2
            values[1] = max(values[1], abs(error))
            values[2] = error
    return [(squared / (len(record.time) - 1), maximum, final)
            for squared, maximum, final in accumulated]


def verify(protocol, report, records, identities, parent):
    with localcontext() as context:
        context.prec = 50
        scale = D(protocol['current_scale_A'])
        tolerance = D(str(protocol['audit_tolerance']))
        minimum = D(str(protocol['minimum_relative_determinant']))
        check(identities == parent['source_identity'], 'independently decoded archive membership')
        taus = {row['tau_s'] for row in report['results']}
        moments = {(cell, tau): [moment(record, D(tau), scale) for record in batch]
                   for cell, batch in records.items() for tau in taus}
        summaries = {}
        scored, comparisons = 0, 0
        for row, ancestor in zip(report['results'], parent['results'], strict=True):
            check(row['target_cell'] == ancestor['target_cell'] and row['tau_s'] == ancestor['selected_tau_s'] and
                  row['calibration_context'] == ancestor['calibration_context'], 'same inherited test fold')
            calibration = [x for c in row['training_cells'] for x in moments[c, row['tau_s']]]
            stats = [sum(xs) / len(calibration) for xs in zip(*calibration, strict=True)]
            optimality(row, stats, minimum, tolerance)
            batch = records[row['target_cell']]
            outcomes = [prediction(r, row, scale) for r in batch]
            for j, (name, score) in enumerate(row['scores'].items()):
                mean_squares, max_errors = [], []
                for record, observed, independent in zip(batch, score['records'], outcomes, strict=True):
                    check(observed['nonanchor_count'] == len(record.time) - 1 and
                          observed['operation'] == record.operation, 'same matched discharge samples')
                    for field, expected in zip(('MSE_K2', 'maximum_abs_K', 'final_signed_K'), independent[j], strict=True):
                        close(observed[field], expected, tolerance, field)
                    mean_squares.append(independent[j][0])
                    max_errors.append(independent[j][1])
                    comparisons += len(record.time) - 1
                rmse = (sum(mean_squares) / len(mean_squares)).sqrt()
                close(score['macro_RMSE_K'], rmse, tolerance, 'cell-macro RMSE')
                close(score['maximum_abs_K'], max(max_errors), tolerance, 'cell maximum error')
                summaries.setdefault((row['target_group'], row['calibration_context'], name), []).append(rmse)
                scored += 1
        for (group, fold, arm), values in summaries.items():
            observed = report['group_mean_cell_RMSE_K'][group][fold][arm]
            close(observed, sum(values) / len(values), tolerance, 'group mean cell RMSE')
        counts = report['counts']
        check(scored == counts['scored_model_roles'] and comparisons == counts['forecast_comparisons'],
              'matched number of score roles and nonanchor forecasts')
        return {'status': 'PASS', 'freeze_sha256': report['freeze_sha256'], 'counts': counts,
                'verified_training_regions': len(report['results']), 'verified_forecast_points': comparisons,
                'decimal_precision': context.prec}
