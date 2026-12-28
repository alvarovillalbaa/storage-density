from fractions import Fraction as Q
import unittest

from cutoff_band import FirstPassage, compare_work
from run_cutoff import Profile


class ThresholdTests(unittest.TestCase):
    def test_first_contact_at_a_rebound_threshold(self):
        profile = Profile(tuple(map(Q, range(4))), (Q(4), Q(7, 2), Q(15, 4), Q(3)))
        atlas = FirstPassage(profile)
        point = atlas.at(Q(7, 2))
        self.assertEqual(point["Ah"], 1)
        self.assertEqual(point["Wh"], Q(15, 4))
        self.assertEqual(atlas.at(Q(3499, 1000))["Ah"], Q(2) + Q(251, 750))
        self.assertEqual(atlas.at(Q(299, 100))["status"], "right_censored")

    def test_work_errors_exchange_order_at_exact_squared_cutoff(self):
        lines = {"zero": (Q(1), Q(0)), "donor": (Q(-9), Q(1))}
        cells = compare_work(lines, Q(3), Q(16, 5))
        self.assertEqual(cells[0], {"cutoff_V2": [9, 10], "lower_absolute_error": "donor"})
        self.assertEqual(cells[1], {"cutoff_V2": [10, Q(256, 25)], "lower_absolute_error": "zero"})
