from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

from series import compare


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "stanford-temperature-rate-v1"))
from curves import Chord
from voltage_profile import Profile, knots
sys.path.pop(0)


def study(a, b):
    cells = {name: Chord.make(tuple(map(Q, q)), tuple(map(Q, v)))
             for name, (q, v) in zip(("a", "b"), (a, b))}
    shapes = tuple(c.profile for c in cells.values())
    domain = knots(shapes, min(p.charge[-1] for p in shapes))
    summed = Profile(domain, tuple(sum(p.at(q) for p in shapes) for q in domain))
    return compare(cells, summed, Q(3))


class SeriesTests(unittest.TestCase):
    def test_terminal_voltage_delays_and_disallows_counting_extra_as_stranded(self):
        result = study(([0, 2], [4, 2]), ([0, 2], [4, 3]))
        self.assertEqual(result["first_cell"]["stop_Ah"], 1)
        self.assertEqual(result["first_cell"]["through_Wh"], Q(29, 4))
        self.assertEqual(result["total_voltage"]["stop_Ah"], Q(4, 3))
        self.assertEqual(result["stranded_Wh"], Q(13, 4))
        self.assertEqual(result["observed_extra_Wh"], Q(25, 12))
        self.assertEqual(result["total_voltage"]["lowest_cell_V"], Q(8, 3))
        self.assertTrue(result["positive_delay_with_below_threshold"])

    def test_right_censor_bound_with_earlier_rebound(self):
        result = study(([0, 1, 2], [4, "2.9", "3.5"]), ([0, "1.5"], [4, 4]))
        self.assertEqual(result["total_voltage"]["state"], "right_censored")
        self.assertEqual(result["delay_coverage"], "observed_lower_bound")
        self.assertEqual(result["observed_delay_Ah"], Q(13, 22))
        self.assertEqual(result["total_voltage"]["lowest_cell_V"], Q("2.9"))
        self.assertIsNone(result["stranded_Wh"])

    def test_clipped_support_and_closed_endpoint_tie(self):
        result = study(([0, 2], [4, 3]), ([0, 1], [4, 4]))
        self.assertEqual(result["first_cell"]["state"], "right_censored")
        self.assertEqual(result["total_voltage"]["state"], "right_censored")
        self.assertIsNone(result["observed_delay_Ah"])
        self.assertEqual(result["first_cell"]["through_Wh"], Q(31, 4))
        tied = study(([0, 1], [4, 3]), ([0, 2], [4, 2]))
        self.assertEqual(tied["first_cell"]["limiting_cells"], ["a", "b"])
        self.assertEqual(tied["first_cell"]["stop_Ah"], 1)
        self.assertEqual(tied["total_voltage"]["stop_Ah"], 1)
        self.assertFalse(tied["positive_delay_with_below_threshold"])

    def test_at_entry_is_not_censored_and_undefined_fraction_is_retained(self):
        result = study(([0, 1], [3, 2]), ([0, 1], [2, 1]))
        self.assertEqual(result["first_cell"]["state"], "initial_at_or_below")
        self.assertEqual(result["total_voltage"]["state"], "initial_at_or_below")
        self.assertEqual(result["total_voltage"]["stop_Ah"], 0)
        self.assertEqual(result["total_voltage"]["strictly_below_cells"], ["b"])
        self.assertEqual(result["observed_delay_Ah"], 0)
        self.assertIsNone(result["stranded_fraction"])
