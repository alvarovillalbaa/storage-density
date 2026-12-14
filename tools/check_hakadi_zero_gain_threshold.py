"""Localize the cell 1 refitted threshold after the frozen alignment study."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parents[1] / "successors/hakadi-zero-gain-alignment-v1"
sys.path.insert(0, str(STUDY))

from run_alignment_envelope import Difference, bind, digest, encoded, require, settings, source_traces
from audit_alignment_envelope import LiteralContrast, literal


def localize(study_pin):
    observed = STUDY / "results/study.json"
    require(digest(observed) == study_pin, "pinned first alignment study")
    _, affine, context, refit, _ = bind()
    cell = 1
    q0, q1, radius, threshold, _ = settings(affine, refit, cell)
    primary = source_traces(context)
    independent = literal(context)
    curve = Difference(primary[cell, 1], primary[cell, 2], q0, q1, radius)
    audit = LiteralContrast(independent[cell, 1], independent[cell, 2], q0, q1, radius)

    left, right = -radius, radius
    accepted = curve.fit(q0-radius, q1+left)
    require(accepted["minimum_V"] <= threshold < curve.fit(q0+radius, q1+right)["minimum_V"],
            "threshold is crossed inside the registered domain")
    bisections = 0
    while right-left > Q(1, 1000000):
        middle = (left+right)/2
        fit = curve.fit(q0-radius, q1+middle)
        if fit["minimum_V"] <= threshold:
            left, accepted = middle, fit
        else:
            right = middle
        bisections += 1

    rejected = curve.fit(q0+radius, q1+right)
    require(audit.extrema(accepted, (q0-radius, q1+left)) <= threshold
            < audit.extrema(rejected, (q0+radius, q1+right)),
            "independent union and intersection separate the shift domains")
    return {"status": "PASS", "phase": "post_capture_diagnostic", "study_sha256": study_pin,
            "cell": cell, "threshold_V": threshold, "bisections": bisections,
            "all_shifts_meeting_threshold_Ah": [-radius, left],
            "all_shifts_exceeding_threshold_Ah": [right, radius],
            "remaining_shift_bracket_Ah": [left, right],
            "accepted_union_affine_fit": accepted,
            "rejected_intersection_affine_fit": rejected, "literal_extremum_vertices": audit.points}


def exact_crossing(bracket):
    """Resolve the retained narrow bracket when its active chord crosses on one piece."""
    _, affine, context, refit, _ = bind()
    cell = bracket["cell"]
    q0, q1, radius, threshold, _ = settings(affine, refit, cell)
    primary = source_traces(context)
    independent = literal(context)
    curve = Difference(primary[cell, 1], primary[cell, 2], q0, q1, radius)
    audit = LiteralContrast(independent[cell, 1], independent[cell, 2], q0, q1, radius)
    lo, hi = bracket["remaining_shift_bracket_Ah"]
    left, right = q1+lo, q1+hi
    require(not any(left < x < right for x in audit.x), "one literal right-endpoint piece")
    (a, v, _), (b, w, _), (c, y, _) = bracket["rejected_intersection_affine_fit"]["support"]
    require(q0+radius <= a < b < left < right == c
            and (v, w, y) == tuple(audit.volts(x) for x in (a, b, c)),
            "common first two chord charges and a moving right endpoint")

    def excess_at(x):
        return (x-b)*v+(b-a)*audit.volts(x)-(x-a)*(w+2*threshold)

    f0, f1 = excess_at(left), excess_at(right)
    require(f0 < 0 < f1, "strictly increasing chord crosses the threshold")
    root = left+(right-left)*(-f0)/(f1-f0)
    require(left < root < right and excess_at(root) == 0, "exact threshold root")
    union = curve.fit(q0-radius, root)
    require(audit.extrema(union, (q0-radius, root)) == threshold, "whole accepted union meets the threshold")
    return {"status": "PASS", "phase": "post_capture_exact_crossing", "cell": cell,
            "threshold_shift_Ah": root-q1, "threshold_V": threshold,
            "meeting_interval_Ah": [-radius, root-q1], "exceeding_interval_Ah": [root-q1, radius],
            "exceeding_left_endpoint_excluded": True, "accepted_union_affine_fit": union,
            "strict_chord": {"first_points_Ah": [a, b], "right_piece_Ah": [left, right],
                             "endpoint_excess_V_Ah": [f0, f1]},
            "literal_extremum_vertices": audit.points}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--prove-crossing", action="store_true")
    args = cli.parse_args()
    first = localize(args.study_sha256)
    result = {"bracket": first, "exact": exact_crossing(first)} if args.prove_crossing else first
    print(encoded(result).decode(), end="")
