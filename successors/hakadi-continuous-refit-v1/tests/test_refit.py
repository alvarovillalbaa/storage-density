from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_refit import Curve, optimize
from audit_refit import checked_maximum, dual_bound


class RefitTests(unittest.TestCase):
    def test_exact_gain_objectives_and_independent_dual(self):
        q = [Q(0), Q(1, 2), Q(1)]
        zeros = [Q(0)] * 3
        pulse = q, [Q(1)] * 3
        fast = q, zeros, [Q(0), Q(1), Q(0)]
        roles = [((q, [Q(0), Q(peak), Q(0)], zeros), fast, pulse, Q(0)) for peak in (1, 2)]
        curves = [Curve(q, *role) for role in roles]
        plan = dict(common_width_V="1/200000", separate_width_V="1/1000000",
                    maximum_rounds_per_fit=4, interior_cut_bits=24)
        bounds = [(Q(0), Q(0))] * 2
        common = optimize(plan, curves, [q, q], "common", bounds)
        self.assertEqual(common["minimum_V"], [Q(1, 4), Q(1, 4)])
        self.assertEqual([w["fit"]["gain"] for w in common["witnesses"]], [Q(3, 2), Q(3, 2)])
        self.assertEqual(dual_bound(common["dual"], roles, [q, q], bounds, "common"), Q(1, 4))
        self.assertEqual(checked_maximum(q, roles[0], common["witnesses"][0]), (Q(1, 4), 2))
        zero = optimize(plan, curves[:1], [q], "zero", bounds[:1])
        self.assertEqual(zero["minimum_V"], [Q(1, 2), Q(1, 2)])
        separate = optimize(plan, curves[1:], [q], "separate", bounds[:1])
        self.assertEqual(separate["minimum_V"], [Q(0), Q(0)])

    def test_continuous_candidate_can_be_between_sampled_knots(self):
        q = [Q(0), Q(1)]
        zeros = [Q(0), Q(0)]
        curve = Curve(q, (q, zeros, zeros), (q, zeros, [Q(0), Q(-1)]), (q, [Q(1), Q(0)]), Q(0))
        self.assertEqual(curve.at(Q(1, 2)), (Q(0), Q(-1, 4)))
        maximum, selected = curve.maximum({"gain": 1, "shift_Ah": 0, "offset_V": 0, "slope_V_per_Ah": 0}, 24)
        self.assertEqual((maximum["absolute_V"], maximum["charge_Ah"], selected),
                         (Q(1, 4), Q(1, 2), Q(1, 2)))
