"""Authored exact current fits and independently checked interpolation."""

from fractions import Fraction as Q
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_envelope import audit_case
from run_envelope import common_window
from envelope import summarize
from voltage_profile import Profile


class EnvelopeTests(unittest.TestCase):
    def test_variable_resistance_can_fit_when_a_fixed_value_cannot(self):
        rates = tuple(map(Q, range(1, 5)))
        points = [(Q(0), tuple(10 - i for i in rates)), (Q(1), tuple(20 - 3 * i for i in rates))]
        verdict = summarize(points, rates, {})
        self.assertEqual(verdict["variable_R_minimum_error_V"], 0)
        self.assertEqual(verdict["constant_R_minimum_error_V"], Q(3, 2))
        self.assertEqual(verdict["constant_R_range_ohm"], [2, 2])

    def test_resistance_constraint_blocks_upward_voltage(self):
        rates = tuple(map(Q, range(1, 5)))
        verdict = summarize([(Q(0), rates), (Q(1), rates)], rates, {})
        self.assertEqual(verdict["variable_R_minimum_error_V"], Q(3, 2))
        self.assertEqual(verdict["variable_R_binding"]["effective_R_range_ohm"], [0, 0])

    def test_continuous_tolerance_splits_a_segment(self):
        rates = tuple(map(Q, range(1, 4)))
        points = [(Q(0), tuple(map(Q, (3, 2, 1)))), (Q(1), tuple(map(Q, (3, 3, 1))))]
        result = summarize(points, rates, {"1/4": Q(1, 4)})
        self.assertEqual(result["fraction_requiring_larger_error"]["1/4"], Q(1, 2))
        self.assertEqual(result["variable_R_minimum_error_V"], Q(1, 2))

    def test_independent_pair_constraints_cover_both_endpoint_alignments(self):
        random = Random(5021)
        rates = tuple(map(Q, (1, 3, 4, 9)))
        tolerances = {x: Q(x) for x in ("1/4", "1/2")}
        for _ in range(90):
            traces = [Profile(tuple(map(Q, (0, *sorted(random.sample(range(1, 25), 4))))),
                              tuple(Q(random.randrange(-5, 20), 4) for _ in range(5))) for rate in rates]
            for end_aligned in (False, True):
                points = common_window(traces, end_aligned)
                found = summarize(points, rates, tolerances)
                self.assertEqual(audit_case(traces, rates, end_aligned, found, tolerances), len(points))
