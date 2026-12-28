"""Invented exact-arithmetic cases for arbitrary window endpoints."""

from fractions import Fraction as Q
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_windows import certify, upper_bound
from run_windows import UNIT, window_record
from windows import longest_window


def exhaustive_width(points):
    width = Q(0)
    for fixed, value in points:
        alternatives = list(points)
        for (a, av), (b, bv) in zip(points, points[1:]):
            if min(av, bv) < value < max(av, bv):
                alternatives.append((a + (b - a) * Q(value - av, bv - av), value))
        for x, y in alternatives:
            if (fixed - x) * (value - y) <= 0:
                width = max(width, abs(x - fixed))
    return width


class WindowTests(unittest.TestCase):
    def test_left_endpoint_inside_affine_segment(self):
        points = [(0, 0), (2, 4), (4, 1), (6, 6)]
        self.assertEqual(longest_window(points), (Q(1, 2), 4))
        self.assertTrue(upper_bound(points, Q(7, 2)))

    def test_reflected_scan_finds_right_endpoint_between_knots(self):
        points = [(0, 0), (2, 5), (4, 2), (6, 6)]
        self.assertEqual(longest_window(points), (2, Q(11, 2)))
        self.assertTrue(upper_bound(points, Q(7, 2)))

    def test_flat_window_and_biased_tie(self):
        flat = [(0, 0), (2, 4), (5, 4), (7, 7)]
        self.assertEqual(longest_window(flat), (2, 5))
        self.assertFalse(upper_bound(flat, 2))
        points = [(0, 0), (UNIT, UNIT // 100)]
        nominal = window_record(points, 0)
        worst = window_record(points, 10)
        self.assertEqual(nominal["longest_window_mAh"], 0)
        self.assertIsNone(nominal["witness_mAh"])
        self.assertEqual(worst["witness_mAh"], [0, 1000])
        self.assertEqual(worst["witness_mean_gap_mV"], 10)
        certify(points, nominal, 0)
        certify(points, worst, 10)

    def test_agrees_with_exhaustive_vertices_on_600_tiny_curves(self):
        random = Random(602)
        for _ in range(600):
            depths = [0, *sorted(random.sample(range(1, 31), random.randrange(1, 9)))]
            points = [(x, Q(random.randrange(-20, 21), 3)) for x in depths]
            a, b = longest_window(points)
            width = b - a
            self.assertEqual(width, exhaustive_width(points), points)
            self.assertTrue(upper_bound(points, width), points)
            if width:
                self.assertFalse(upper_bound(points, Q(width, 2)), points)
