"""Rebuild continuous Hakadi residuals with literal pulse readback and Simpson identities."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import accumulate, pairwise

from audit_pulse import SCALE, TICK_CHARGE, linear, read_pulses
from run_refinement import digest, encoded, require
from run_common import prior


def literal_curves(context):
    pulse_plan, archives, static, roles = context
    traces = {}
    rows_by_role = prior.points(static, roles)
    for role in roles:
        rows = rows_by_role[role["name"]]
        increments = ((b[0]-a[0])*Q(b[2]+a[2], TICK_CHARGE) for a, b in pairwise(rows))
        traces[role["cell"], role["label_rate_C"]] = (
            list(accumulate(increments, initial=Q(0))),
            [Q(row[1], SCALE) for row in rows], [Q(row[2], SCALE) for row in rows],
        )
    return traces, {cell: read_pulses(data, pulse_plan)[1] for cell, data in archives.items()}


def direct(q, origin, slow, fast, pulse, fit):
    gain, shift, offset, gradient = fit
    x = q + shift
    q1, v1, i1 = slow
    q2, v2, i2 = fast
    predicted = offset + gradient*(q-origin) + gain*linear(*pulse, q)*(linear(q2, i2, x)-linear(q1, i1, x))
    return linear(q1, v1, x) - linear(q2, v2, x) - predicted


def midpoint_pieces(lo, hi, origin, slow, fast, pulse, fit):
    shift = fit[1]
    shifted = [x-shift for xs in (slow[0], fast[0])
               for x in xs[bisect_right(xs, lo+shift):bisect_left(xs, hi+shift)]]
    response = pulse[0][bisect_right(pulse[0], lo):bisect_left(pulse[0], hi)]
    breaks = sorted({lo, hi, *shifted, *response})
    left = direct(lo, origin, slow, fast, pulse, fit)
    for a, b in pairwise(breaks):
        middle = direct((a+b)/2, origin, slow, fast, pulse, fit)
        right = direct(b, origin, slow, fast, pulse, fit)
        candidates = [(a, left), (b, right)]
        curvature = 2*(left+right-2*middle)
        if curvature:
            drift = right-left-curvature
            t = -drift/(2*curvature)
            if 0 < t < 1:
                # Lagrange basis through t = 0, 1/2 and 1.
                ordinate = (2*(t-Q(1, 2))*(t-1)*left
                            + 4*t*(1-t)*middle + 2*t*(t-Q(1, 2))*right)
                candidates.append((a+(b-a)*t, ordinate))
        yield candidates, (b-a)*(left+4*middle+right)/6
        left = right


def audit(plan, affine, context, source, archived, marker, path, evaluate):
    result = evaluate(plan, affine, context, source, archived, marker,
                      read_curves=literal_curves, segmenter=midpoint_pieces, at=direct)
    require(path.read_bytes() == encoded(result), "literal continuous extrema and work enclosure")
    cases = [v for cell in result["cells"].values() for v in cell.values()]
    gaps = [gap for case in cases for gap in case["gaps"]]
    return {"status": "PASS", "study_sha256": digest(path), "witnesses_checked": len(cases),
            "archived_anchor_residuals_checked": len(result["anchors_Ah"])*len(cases),
            "ordered_piecewise_quadratics_checked": sum(gap["pieces"] for gap in gaps),
            "interior_stationary_points_checked": sum(gap["interior_stationary_points"] for gap in gaps),
            "charge_gaps_checked": len(gaps)}
