import unittest

from alarm import Column, summarize


class StaticAlarmTests(unittest.TestCase):
    def test_closed_alarm_endpoint_and_unresolved_core(self):
        result = summarize([
            Column("1", 0, (32, 33), (29, 31)),
            Column("1", 1, (28, 29), (27, 29)),
            Column("1", 2, (30, 31), (0, 100)),
        ], 31)
        self.assertEqual(result["unresolved_columns"], 1)
        self.assertEqual(result["complete_hot_detection"],
                         {"highest_threshold_C": 29, "counts": (1, 1, 0, 1)})
        self.assertEqual(result["equal_threshold_counts"], (0, 1, 0, 0))
        self.assertIsNone(result["guaranteed_separation_threshold_C_open_closed"])
        self.assertEqual(result["minimum_definitely_wrong_columns"], 0)

    def test_true_separation_is_open_at_cool_bound_and_closed_at_hot_bound(self):
        result = summarize([
            Column("1", 0, (32, 33), (30, 31)),
            Column("1", 1, (28, 29), (27, 29)),
        ], 31)
        self.assertEqual(result["guaranteed_separation_threshold_C_open_closed"], (29, 30))
        self.assertFalse(result["hot_cool_inversion"]["rules_out_separation_even_with_favorable_readings"])

    def test_even_equal_extremal_surface_bounds_rule_out_perfect_separation(self):
        result = summarize([
            Column("1", 0, (32, 33), (28, 30)),
            Column("1", 1, (28, 29), (30, 31)),
        ], 31)
        self.assertEqual(result["minimum_definitely_wrong_columns"], 1)
        inversion = result["hot_cool_inversion"]
        self.assertTrue(inversion["rules_out_separation_even_with_favorable_readings"])
        self.assertEqual(inversion["minimum_cool_minus_hot_surface_K"], 0)

    def test_no_hot_columns_is_not_two_class_separation(self):
        result = summarize([Column("1", 0, (28, 29), (27, 29))], 31)
        self.assertIsNone(result["complete_hot_detection"])
        self.assertIsNone(result["guaranteed_separation_threshold_C_open_closed"])
        self.assertIsNone(result["hot_cool_inversion"])
        self.assertEqual(result["minimum_definitely_wrong_columns"], 0)
