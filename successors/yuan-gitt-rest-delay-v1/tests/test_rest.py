from decimal import Decimal as D
import unittest

from rest import analyze, milliseconds, observations


PLAN = {"landmarks_s": [1, 2], "thresholds_mV": [1, 5, 10],
        "early_flatness": {"from_s": 1, "to_s": 2, "change_at_most_mV": 1, "later_deviation_above_mV": 10}}


class RestTests(unittest.TestCase):
    def test_relative_clock_is_integer_milliseconds(self):
        self.assertEqual(milliseconds("3:00:00.000"), 10800000)
        self.assertEqual(milliseconds("1:02:03.400"), 3723400)
        with self.assertRaisesRegex(ValueError, "relative-time"):
            milliseconds("0:60:00.000")

    def test_nonmonotone_tail_changes_the_latest_violation(self):
        points = [(100 + i, D(text)) for i, text in enumerate(("4.000", "4.003", "3.994", "4.006", "4.001", "4.000"))]
        result = analyze(points, PLAN)
        at_one = result["landmarks"]["1"]
        self.assertEqual(at_one["signed_delta_mV"], 3)
        self.assertEqual(at_one["worst_remaining_mV"], 6)
        self.assertEqual(at_one["worst_source_row"], 102)
        self.assertEqual(result["settling_s"], {"1": 4, "5": 4, "10": 0})

    def test_early_flatness_can_miss_slow_relaxation(self):
        points = [(i, D(v)) for i, v in enumerate(("4.1", "4.012", "4.011", "4.000"))]
        result = analyze(points, PLAN)
        self.assertEqual(result["early_change_mV"], 1)
        self.assertIs(result["false_flatness"], True)

    def test_rest_rejects_nonzero_current_and_missing_seconds(self):
        row = lambda n, current, clock: [str(n), "Rest", "4", "1", "4", current, "4.0", "0", "0", clock, ""]
        first = row(61, "0", "0:00:00.000")
        with self.assertRaisesRegex(ValueError, "rest clock and zero current"):
            observations([first, row(62, "0.001", "0:00:01.000")], 1)
        with self.assertRaisesRegex(ValueError, "rest clock and zero current"):
            observations([first, row(62, "0", "0:00:02.000")], 1)
