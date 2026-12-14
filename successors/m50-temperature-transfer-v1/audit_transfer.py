"""Verify coefficient optimality and work metrics from a separate CSV decoder."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise

from run_transfer import admit, bind, encode, recorded, require
from audit_temperature import literal, literal_grid


def errors(grid, readings, rates, col):
    span = rates[-1] - rates[0]
    matrix = {}
    for j in (1, 2):
        lower, upper = rates[-1] - rates[j], rates[j] - rates[0]
        matrix[str(rates[j])] = [
            (q, (span * v[j] - lower * v[0] - upper * v[-1]) / span,
             (span * temp[j] - lower * temp[0] - upper * temp[-1]) / span)
            for q, (v, *signals) in zip(grid, readings, strict=True) for temp in [signals[col]]
        ]
    return matrix


def certify(beta, curves, box):
    peak = Q(-1)
    active = []
    count = 0
    for rows in curves:
        for _, base, temperature in rows:
            count += 1
            error = base - beta * temperature
            radius = abs(error)
            if radius > peak:
                peak, active = radius, []
            if radius == peak:
                if error >= 0:
                    active.append(-temperature)
                if error <= 0:
                    active.append(temperature)
    left, right = min(active), max(active)
    require(-box <= beta <= box and (beta == -box or left <= 0) and (beta == box or right >= 0),
            "bounded global optimum by convex active slopes")
    require(beta == 0 or (left < 0 if beta > 0 else right > 0), "closest optimum to zero")
    return peak, count


def measure(rows, coefficient, target):
    values = [(q, b - t * coefficient) for q, b, t in rows]
    error = max(abs(e) for _, e in values)
    at = max(q for q, e in values if abs(e) == error)
    cumulative = extrema = Q(0)
    for (x0, y0), (x1, y1) in pairwise(values):
        span = abs(x1 - x0)
        if y0 != y1:
            zero = y0 / (y0 - y1)
            if 0 < zero < 1:
                extrema = max(extrema, abs(cumulative + (span * zero) * (y0 / 2)))
        midpoint_voltage = y0 + (y1 - y0) / 2
        cumulative += span * midpoint_voltage
        extrema = max(extrema, abs(cumulative))
    return {"max_abs_voltage_error_V": error, "peak_coordinate_Ah": at,
            "signed_terminal_work_error_Wh": cumulative, "max_abs_cumulative_work_error_Wh": extrema,
            "meets_voltage_target": error <= target}


def audit(inputs, marker, saved):
    plan, old, source, _, inherited, rates = inputs
    records, first_contact = literal(source, old, Q(plan["cutoff_V"]))
    require(all(saved.get(k) == v for k, v in marker.items()) and sorted(records) == plan["expected_cells"]
            and len(records) * len(rates) == sum(len(r) for r in records.values()), "frozen record and cohort")
    for cell, contacts in first_contact.items():
        require(contacts == {Q(k): Q(v) for k, v in inherited["first_3V_contacts_Ah"][cell].items()},
                "exact cutoff parity with separate source decoder")
    box, target = Q(plan["beta_limit_V_per_K"]), Q(plan["diagnostic_voltage_target_V"])
    checked_cells = fits = checks = knots = constraints = 0
    primary = 0
    for alignment in plan["alignments"]:
        domains = {}
        for cell, trace in records.items():
            grid, readings = literal_grid(trace, rates, first_contact[cell], alignment == "end", True)
            knots += len(grid)
            if alignment == "end":
                grid.reverse()
                readings.reverse()
            domains[cell] = grid, readings
        for col, channel in enumerate(plan["channels"]):
            matrix = {c: errors(*data, rates, col) for c, data in domains.items()}
            for cell, row in saved["results"][alignment][channel].items():
                donors = sorted(set(records) - {cell})
                grid, _ = domains[cell]
                require(row["training_cells"] == donors and list(map(Q, row["ordered_charge_endpoints_Ah"])) == [grid[0], grid[-1]]
                        and row["knots"] == len(grid), "exact support and disjoint full donor cells")
                coef = {arm: Q(value) for arm, value in row["coefficient_V_per_K"].items()}
                require(set(coef) == {"zero", "donor", "oracle"} and coef["zero"] == 0, "registered fit roles")
                training, evaluated = certify(coef["donor"], (r for k in donors for r in matrix[k].values()), box)
                optimum, oracle_evaluated = certify(coef["oracle"], matrix[cell].values(), box)
                fits += 2
                constraints += evaluated + oracle_evaluated
                actual = {}
                for arm, beta in coef.items():
                    metrics = {key: measure(rows, beta, target) for key, rows in matrix[cell].items()}
                    require(encode(metrics) == encode(row["query_scores"][arm]), "exact query peak and continuous work scores")
                    actual[arm] = max(m["max_abs_voltage_error_V"] for m in metrics.values())
                    checks += len(metrics)
                require(training == Q(row["training_max_abs_voltage_error_V"]) and optimum == actual["oracle"]
                        and encode(actual) == encode(row["max_abs_voltage_error_V"]), "fold maxima and oracle residual")
                if alignment == "start" and col == 0:
                    primary += actual["donor"] < actual["zero"]
                checked_cells += 1
    require(checked_cells == 12 and fits == 24 and checks == 72 and knots > 0
            and primary == saved["primary_improvements"] and (primary == 3) == saved["primary_met"],
            "complete fold and primary criterion verification")
    return {"status": "PASS", "source_cells": len(records), "source_discharge_traces": sum(map(len, records.values())),
            "distinct_aligned_cell_knots": knots, "full_cell_folds": checked_cells, "bounded_optima_checked": fits,
            "residual_constraints_decoded": constraints, "query_metric_records_checked": checks,
            "primary_improvements": primary}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    inputs, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    saved = recorded(marker, args.study_sha256)
    result = audit(inputs, marker, saved)
    print(encode(result | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
