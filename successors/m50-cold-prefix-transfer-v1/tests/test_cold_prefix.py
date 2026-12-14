from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_cold_prefix import check_losses
from run_cold_prefix import forecast, gain_bounds


class TransferTest(unittest.TestCase):
    def test_shared_true_energy_disambiguates_two_marginal_losses(self):
        baseline, shifted, actual = (Q(6),) * 3, (Q(7),) * 3, (Q(8), Q(9), Q(10))
        self.assertEqual(gain_bounds(baseline, shifted, actual), (1, 1))
        self.assertEqual(check_losses(baseline, shifted, actual), (1, 1))

    def test_brackets_admit_both_gain_and_loss(self):
        base, shifted, truth = (Q(0), Q(2), Q(4)), (Q(2),) * 3, (Q(1), Q(2), Q(3))
        self.assertEqual(gain_bounds(base, shifted, truth), (-1, 2))
        self.assertEqual(check_losses(base, shifted, truth), (-1, 2))

    def test_bracket_overlap_has_nonnegative_donor_remainder(self):
        table = {"prefix": {"work_Wh": tuple(map(Q, (1, 2, 4)))},
                 "cutoff": {"work_Wh": tuple(map(Q, (3, 4, 6)))}}
        self.assertEqual(forecast([table], "prefix", "cutoff", tuple(map(Q, (8, 9, 10)))), (8, 11, 15))
        table["cutoff"]["work_Wh"] = None
        self.assertIsNone(forecast([table], "prefix", "cutoff", (Q(8), Q(9), Q(10))))
