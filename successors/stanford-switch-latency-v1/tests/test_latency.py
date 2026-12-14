from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from latency import Trace
from run_latency import study


def trace(points):
    return Trace([tuple(map(Q, point)) for point in points])


class LatencyTests(unittest.TestCase):
    def test_rebound_keeps_earlier_eligible_latch(self):
        t = trace([(6, 4, 1), (7, "3.2", 1), (8, "3.7", 1), (9, 3, 1)])
        bias = Q("0.025")
        touch = t.first(Q(3))
        self.assertEqual(touch, 3)
        self.assertEqual(t.guard(touch, 1, bias, 1000), 3225)
        early, late = t.endpoints(3225, 1, bias, 1000)
        self.assertLess(early, late)
        self.assertEqual(late, 2)
        self.assertGreater(t.endpoints(3224, 1, bias, 1000)[1], touch)

    def test_time_zero_is_included_and_pre_origin_is_unreachable(self):
        t = trace([(0, "3.1001", 1), (2, 3, 1)])
        touch = t.first(Q(3))
        bias = Q("0.025")
        self.assertEqual(t.guard(touch, 2, bias, 1000), 3126)
        self.assertEqual(t.endpoints(3126, 2, bias, 1000), (2, 2))
        self.assertIsNone(t.guard(touch, 3, bias, 1000))

    def test_voltage_current_cross_term_in_work(self):
        t = trace([(0, 4, 1), (2, 3, 2)])
        self.assertEqual(t.work(Q(1)), Q(7, 5400))
        self.assertEqual(t.work(Q(2)), Q(31, 10800))
        with self.assertRaisesRegex(ValueError, "outside the trace"):
            t.work(Q(3))

    def test_aggregate_preserves_unreachable_common_deadline(self):
        plan = {"version": "fixture", "floor_V": "3", "readout_bias_halfwidth_V": "0.025",
                "threshold_codes_per_V": 1000, "delay_s": ["0", "1", "2"],
                "fixed_additional_guard_mV": [0, 50],
                "cohort": {"models": ["LFP"], "cells": [1, 2], "temperature_C": [5], "label_rate_C": [1]}}
        fast, slow = ("LFP_k1_1C_05degC.xlsx", "LFP_k2_1C_05degC.xlsx")
        result = study(plan, "fixture", {fast: trace([(0, "3.1", 1), (1, 3, 1)]),
                                          slow: trace([(0, "3.1", 1), (2, 3, 1)])})
        delays = result["by_delay_s"]
        self.assertEqual(delays["0"]["common_threshold_mV"], 3025)
        self.assertEqual(delays["1"]["common_threshold_mV"], 3125)
        self.assertIsNone(delays["2"]["common_threshold_mV"])
        self.assertEqual(delays["2"]["too_late_even_at_opening"], [fast])
        self.assertEqual(result["by_additional_guard_mV"]["50"]["supported_delay_s"], Q(1, 2))
