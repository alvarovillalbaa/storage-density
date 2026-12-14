import unittest
from fractions import Fraction as Q

import run_bias  # Makes the frozen parent interpolation module available.
from alignment import fit, free_bias_minimum
from audit_bias import can_improve


def knot(charge, volts, step):
    return {"q_mAh": Q(charge), "v30_mV": Q(volts), "pulse_step": step}


class AlignmentTests(unittest.TestCase):
    def test_exact_interior_minimum(self):
        result = free_bias_minimum([Q(0), Q(2), Q(3)], [Q(3), Q(2), Q(0)])
        self.assertEqual(result, (Q(1, 4), Q(1, 2)))

    def test_opposite_throughput_shifts_and_shared_bias(self):
        line = [knot(0, 30, 3), knot(8, 46, 5)]
        falling = [knot(0, 30, 13), knot(8, 14, 15)]
        rising_branch = ("charge", 1, [knot(4, 48, 7)], line)
        falling_branch = ("discharge", -1, [knot(4, 24, 17)], falling)
        result = fit([rising_branch, falling_branch], Q(2), True)
        self.assertEqual(result["maximum_error_mV"], 4)
        self.assertEqual(result["voltage_bias_mV"], 10)
        self.assertEqual(result["charge_shift_mAh"], -2)

    def test_cannot_strictly_improve_at_boundary(self):
        self.assertFalse(can_improve([Q(0), Q(2)], [Q(0), Q(3)], Q(1), True))
        self.assertTrue(can_improve([Q(0), Q(2)], [Q(0), Q(3)], Q(11, 10), True))
        self.assertFalse(can_improve([Q(4)], [Q(6)], Q(4), False))

    def test_joint_bias_differs_from_separate_biases(self):
        constant = [knot(1, 20, 3), knot(7, 20, 5)]
        a = ("charge", 1, [knot(4, 24, 7)], constant)
        b = ("discharge", -1, [knot(4, 10, 9)], constant)
        self.assertEqual(fit([a, b], Q(2), True)["maximum_error_mV"], 7)
        self.assertEqual(fit([a, b], Q(2), False)["maximum_error_mV"], 10)
        self.assertEqual(fit([a], Q(2), True)["maximum_error_mV"], 0)
        self.assertEqual(fit([b], Q(2), True)["maximum_error_mV"], 0)


if __name__ == "__main__":
    unittest.main()
