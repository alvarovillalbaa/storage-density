"""Check the donor folds and paired contrasts using affine-region vertices."""

from fractions import Fraction as Q
from itertools import combinations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def vertex_bounds(additive, correction, truth):
    values, count = [], 0
    for observed in truth:
        # At fixed observed energy, these lines divide the (A, correction)
        # rectangle into regions on which the paired contrast is affine.
        lines = {(1, 0, x) for x in (*additive, 0, observed)}
        lines.update((0, 1, x) for x in correction)
        lines.update(((1, 1, 0), (1, 1, observed)))
        vertices = set()
        for (a, b, d), (e, f, g) in combinations(lines, 2):
            determinant = a * f - b * e
            if determinant:
                x = Q(d * f - b * g) / determinant
                y = Q(a * g - d * e) / determinant
                if additive[0] <= x <= additive[1] and correction[0] <= y <= correction[1]:
                    vertices.add((x, y))
        for x, y in vertices:
            uncorrected = x if x > 0 else 0
            corrected = x + y if x + y > 0 else 0
            values.append(abs(observed - corrected) - abs(observed - uncorrected))
        count += len(vertices)
    return min(values), max(values), count


def middle(values):
    values = sorted(values)
    return (values[(len(values) - 1) // 2] + values[len(values) // 2]) / 2


def confirm():
    result = json.loads((HERE / "results/study.json").read_bytes())
    forecasts, vertices, rosters = 0, 0, 0
    for cutoff in result["cutoffs_V"].values():
        rows = {(x["cell"]["model"], x["cell"]["label"]): x for x in cutoff["rows"]}
        assert len(rows) == 18
        for (model, label), record in rows.items():
            cell = record["cell"]
            a = tuple(map(Q, cell["additive_range"]))
            t = tuple(map(Q, cell["measured_range"]))
            target_capacity = Q(cell["rated_ah"])
            base = Q(cell["additive"])
            actual = Q(cell["measured"])
            assert Q(record["arms"]["additive"]["error_Wh"]) == max(0, base) - actual
            for kind, same in (("same_model", True), ("other_models", False)):
                arm = record["arms"][kind]
                roster = [k for k in rows if k != (model, label) and (k[0] == model) == same]
                assert len(roster) == (5 if same else 12) and list(map(tuple, arm["donors"])) == roster
                rosters += len(roster)
                low, high, values = [], [], []
                for donor in roster:
                    c = rows[donor]["cell"]
                    scale = target_capacity / Q(c["rated_ah"])
                    values.append(scale * (Q(c["measured"]) - Q(c["additive"])))
                    residuals = [scale * (f - d) for f, d in product(map(Q, c["measured_range"]),
                                                                   map(Q, c["additive_range"]))]
                    low.append(min(residuals))
                    high.append(max(residuals))
                correction = middle(values)
                bounds = middle(low), middle(high)
                assert correction == Q(arm["correction_Wh"]) and bounds == tuple(map(Q, arm["correction_box_Wh"]))
                left, right, count = vertex_bounds(a, bounds, t)
                assert (left, right) == tuple(map(Q, arm["contrast_box_Wh"]))
                prediction = max(0, base + correction)
                assert prediction == Q(arm["prediction_Wh"]) and prediction - actual == Q(arm["error_Wh"])
                assert abs(prediction - actual) - abs(max(0, base) - actual) == Q(arm["contrast_Wh"])
                forecasts += 1
                vertices += count
    return {"status": "PASS", "forecast_folds": forecasts, "affine_region_vertices": vertices,
            "donor_memberships": rosters}


if __name__ == "__main__":
    print(json.dumps(confirm(), sort_keys=True))
