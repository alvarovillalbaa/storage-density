from collections import namedtuple
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_m50 import landmarks
from transfer import threshold

PLAN = {"initial_feasible_halfwidth_mV": "10", "bisection_steps": 4, "maximum_cycle_steps": 4}


def pair():
    return [{"label_min": label, "delay_s": 60, "integrated_mAh": [Q(q)] * 2, "voltage_mV": Q(v)}
            for label, q, v in (("a", 3, 104), ("b", 1, 100))]


class TransferTests(unittest.TestCase):
    def test_equal_origin_requires_touching_voltage_bands(self):
        row = threshold(["a", "b"], pair(), None, Q(0), PLAN, Q(1))
        self.assertEqual(row["halfwidth_mV"], [2, 2])
        self.assertEqual(row["at_gitt_reference"], "excluded")

    def test_exact_span_changes_finite_threshold(self):
        row = threshold(["a", "b"], pair(), Q(2), Q(3), PLAN, Q(1))
        self.assertEqual(row["halfwidth_mV"], [1, 1])
        self.assertEqual(row["at_gitt_reference"], "compatible")

    def test_fractional_span_is_retained_exactly(self):
        row = threshold(["a", "b"], pair(), Q(2), Q(19, 6), PLAN, Q(1))
        self.assertEqual(row["halfwidth_mV"], [Q(5, 6)] * 2)

    def test_boundary_and_first_recorded_delay(self):
        P = namedtuple("P", "test_s step_s current volts")
        active = [P(0, 0, 2, 3), P(360, 360, 2, 3)]
        rest = [P(369, 1, 0, 3), P(431, 63, 0, Q(31, 10)), P(553, 185, 0, Q(32, 10))]
        rows = landmarks(active, rest, [60, 180], Q(10))
        self.assertEqual([r["elapsed_s"] for r in rows], [62, 184])
        self.assertEqual([r["integrated_mAh"] for r in rows], [[200, 205]] * 2)
