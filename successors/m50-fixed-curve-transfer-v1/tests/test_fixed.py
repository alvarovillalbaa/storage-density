from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixed_curve import design_support, fit_offsets, inverse, minimum_error, predict


class FixedCurveTests(unittest.TestCase):
    def setUp(self):
        self.curves = {60: [(Q(0), Q(10)), (Q(10), Q(0))],
                       180: [(Q(0), Q(20)), (Q(10), Q(10))]}

    def test_plateau_has_full_closed_preimage(self):
        curve = [(Q(0), Q(10)), (Q(3), Q(10)), (Q(5), Q(8)), (Q(7), Q(6))]
        self.assertEqual(inverse(curve, Q(10), Q(10)), (Q(0), Q(3)))
        self.assertEqual(inverse(curve, Q(7), Q(9)), (Q(4), Q(6)))
        with self.assertRaises(ValueError):
            predict(curve, Q(8))

    def test_supplied_current_support_does_not_depend_on_voltages(self):
        test = {label: (interval, {60: Q(999)}) for label, interval in
                [("inside", (Q(5), Q(6))), ("straddles", (Q(0), Q(0))), ("outside", (Q(20), Q(20)))]}
        _, result = design_support(self.curves, test, [Q(0)], Q(1))
        self.assertEqual(result["inside"]["voltage_bands_mV"]["60"], (Q(3), Q(6)))
        self.assertEqual(result["straddles"]["support"], "partial")
        self.assertEqual(result["outside"]["support"], "outside")

    def test_two_compatible_marginals_can_require_a_positive_joint_error(self):
        test = {"same charge": ((Q(0), Q(10)), {60: Q(10), 180: Q(10)})}
        result = minimum_error(self.curves, test, [Q(0)], Q(0), Q(8), Q(1, 1024))
        lower, upper = result["halfwidth_mV"]
        self.assertLess(lower, Q(5))
        self.assertEqual(upper, Q(5))
        self.assertEqual(result["witness"]["same charge"]["charge_mAh"], Q(5))

    def test_joint_span_applies_across_discharge_origins(self):
        test = {"a": ((Q(0), Q(0)), {60: Q(7), 180: Q(17)}),
                "b": ((Q(10), Q(10)), {60: Q(3), 180: Q(13)})}
        for label, row in test.items():
            self.assertIsNotNone(fit_offsets(self.curves, {label: row}, [Q(0)], Q(3), Q(0)))
        self.assertIsNone(fit_offsets(self.curves, test, [Q(0)], Q(3), Q(0)))
        self.assertIsNotNone(fit_offsets(self.curves, test, [Q(0)], Q(3), Q(3, 2)))
