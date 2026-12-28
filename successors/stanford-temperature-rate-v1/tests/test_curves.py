from fractions import Fraction as Q
import unittest

from curves import Chord, SumCurve, compare, residual_intervals, scalar


class TestCurveTransfer(unittest.TestCase):
    def chord(self, start, end, stop=2):
        return Chord.make([Q(0), Q(stop)], [Q(start), Q(end)])

    def test_additive_curve_cutoff_and_integral_close(self):
        ref = self.chord(4, 3)
        cold = self.chord("7/2", "5/2")
        fast = self.chord(4, 2)
        combo = SumCurve.make(ref, cold, fast)
        self.assertEqual(combo.crossing(Q(3)), ("crossed", Q(1, 2)))
        self.assertEqual(combo.work(Q(1, 2)), Q(13, 8))
        observed = self.chord("7/2", 2)
        error = compare(ref, cold, fast, observed, combo, Q(3), Q("1/40"))
        parts = error["voltage_curve"]
        self.assertEqual(parts["signed_Wh"], parts["charge_reach_Wh"] + parts["common_voltage_Wh"])

    def test_known_trace_sets_support_even_with_longer_target(self):
        ref = self.chord(4, 4, stop=1)
        cold = fast = self.chord(4, "7/2")
        combo = SumCurve.make(ref, cold, fast)
        self.assertEqual(combo.profile.charge[-1], 1)
        self.assertEqual(combo.crossing(Q(3)), ("right_censored", None))

    def test_scalar_abstains_on_censor_or_zero_denominator(self):
        self.assertIsNone(scalar([Q(0), Q(3), Q(4), Q(2)])["multiplicative_Wh"])
        self.assertEqual(scalar([Q(0), None, Q(4), Q(2)])["status"], "censored")
        self.assertEqual(scalar([Q(5), Q(2), Q(1), Q(0)])["additive_clipped_Wh"], 0)

    def test_independent_interaction_intervals(self):
        bands = residual_intervals([[Q(2), Q(3)], [Q(1), Q(2)], [Q(3), Q(4)], [Q(1), Q(2)]])
        self.assertEqual(bands["actual_minus_additive_raw_Wh"], [-3, 1])
        self.assertEqual(bands["actual_minus_multiplicative_Wh"], [-3, 1])
