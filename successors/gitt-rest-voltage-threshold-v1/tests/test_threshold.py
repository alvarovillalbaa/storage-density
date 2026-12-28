import json
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_threshold import encode
from audit_threshold import check_lower
from threshold import Constraints, bracket


def readings(first, last):
    return [{"label_min": 10, "delay_s": 60, "voltage_mV": Q(v), "integrated_mAh": (Q(i), Q(i))}
            for i, v in enumerate((first, last), 1)]


class ThresholdTests(unittest.TestCase):
    def test_order_cycle_disappears_at_touching_bands(self):
        self.verify(readings(100, 104), None, Q(2), None)

    def test_finite_cycle_can_reach_zero_before_band_overlap(self):
        self.verify(readings(104, 100), Q(2), Q(1), Q(1))

    def test_finite_cycle_can_stop_when_the_edge_disappears(self):
        self.verify(readings(100, 104), Q(2), Q(2), Q(3))

    def test_zero_allowance_feasible(self):
        self.assertEqual(bracket(Constraints([10], readings(104, 100), Q(4)), Q(10), 3, 2),
                         (Q(0), Q(0), None))

    def verify(self, rows, rate, expected, zero):
        problem = Constraints([10], rows, rate)
        lo, hi, proof = bracket(problem, Q(10), 3, 2)
        self.assertEqual((lo, hi), (expected, expected))
        self.assertEqual(proof["zero_cycle_weight_mV"], zero)
        self.assertIsNotNone(problem.exclusion(expected - Q(1, 1000)))
        self.assertIsNone(problem.exclusion(expected))
        self.assertEqual(check_lower(lo, json.loads(encode(proof)), rows, [10], rate), 2)
