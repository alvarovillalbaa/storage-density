from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_v2 import base, opening, study


def falling(a, b):
    return base.Trace([(Q(0), Q(a), Q(1)), (Q(2), Q(b), Q(1))])


class OpeningTests(unittest.TestCase):
    def test_partition_preserves_ineligible_openings(self):
        self.assertEqual(opening(falling("2.9", "2.8"), Q(3))["state"], "already_below_floor")
        self.assertEqual(opening(falling("3.9", "3.8"), Q(3))["state"], "right_censored")
        self.assertEqual(opening(falling("3", "2.8"), Q(3))["first_touch_s"], 0)

    def test_common_guard_remains_conditional_and_keeps_time_zero_misses(self):
        p = {"floor_V": "3", "readout_bias_halfwidth_V": "0.025", "threshold_codes_per_V": 1000,
             "delay_s": ["0", "1", "2"], "fixed_additional_guard_mV": [0, 50],
             "cohort": {"models": ["LFP"], "cells": [1, 2, 3], "temperature_C": [5], "label_rate_C": [1]}}
        good, below, absent = base.roster(p)
        result = study({"version": "fixture"}, p, "pin",
                       {good: falling("3.1", "2.9"), below: falling("2.9", "2.8"), absent: falling("3.9", "3.8")})
        self.assertFalse(result["full_roster_in_domain"])
        self.assertEqual(result["eligible"], [good])
        self.assertEqual(result["opening_failures"], [below])
        self.assertEqual(result["right_censored"], [absent])
        table = result["by_delay_s"]
        self.assertEqual(table["1"]["common_on_in_domain_subset"]["threshold_mV"], 3125)
        self.assertIsNone(table["2"]["common_on_in_domain_subset"]["threshold_mV"])
        self.assertEqual(table["2"]["too_late_even_at_opening"], [good])
        card, = table["1"]["by_model_condition"].values()
        self.assertEqual((card["original_count"], card["eligible_count"]), (3, 1))
