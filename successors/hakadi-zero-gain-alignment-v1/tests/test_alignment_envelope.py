from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_alignment_envelope import Difference, enclose, minimax
from audit_alignment_envelope import LiteralContrast, check_cell


class AlignmentEnvelopeTests(unittest.TestCase):
    def test_exact_width_matches_every_vertical_and_triple_lower_bound(self):
        xs = [Q(0), Q(0), Q(1, 2), Q(1), Q(1)]
        for ys in product(map(Q, (0, 1, 2)), repeat=len(xs)):
            points = [(q, y, q) for q, y in zip(xs, ys, strict=True)]
            verticals = [abs(a[1]-b[1])/2 for a, b in combinations(points, 2) if a[0] == b[0]]
            chords = [abs(vb-((c-b)*va+(b-a)*vc)/(c-a))/2
                      for (a, va, _), (b, vb, _), (c, vc, _) in combinations(points, 3) if a < b < c]
            error = max(verticals + chords)
            result = minimax(points)
            self.assertEqual(result["minimum_V"], error)
            self.assertEqual(max(abs(y-result["intercept_V"]-result["slope_V_per_Ah"]*q)
                                 for q, y, _ in points), error)

    def test_unknown_shift_requires_a_fixed_fit_margin_on_linear_data(self):
        q0, q1, radius = Q(1, 4), Q(3, 4), Q(1, 8)
        x = [Q(0), Q(1)]
        a, b = (x, x), (x, [Q(0), Q(0)])
        curve = Difference(a, b, q0, q1, radius)
        plan = {"extrema_width_V": "1/200000", "maximum_shift_splits_per_cell": 4}
        record = enclose(plan, curve, q0, q1, radius, {})
        self.assertEqual(record["best_refitted_V"], [Q(0), Q(0)])
        self.assertEqual(record["worst_refitted_V"], [Q(0), Q(0)])
        fixed = curve.fixed(q0, q1, radius)
        self.assertEqual(fixed["minimum_V"], radius)
        record.update(fixed_nominal=fixed, all_refitted_at_threshold=True, refitted_failure_witness=False,
                      fixed_nominal_at_threshold=False)
        check_cell(plan, LiteralContrast(a, b, q0, q1, radius), record, q0, q1, radius, Q(1, 10), {})
