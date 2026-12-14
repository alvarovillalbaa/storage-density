from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_split import integrate, intervals, summarize
from split import decompose, from_pulses, profile


class RestWorkTests(unittest.TestCase):
    def test_partial_pulses_start_at_the_reversal(self):
        samples = [{"q_mAh": 2, "pulse_charge_mAh": 2, "v30_mV": 3300},
                   {"q_mAh": 5, "pulse_charge_mAh": 3, "v30_mV": 3900}]
        curve = from_pulses([Q(3), Q(2)], [Q(3900), Q(3300)])
        reverse = intervals(samples, "charge", 1800)
        for depth in (Q(0), Q(1), Q(3), Q(7, 2), Q(5)):
            self.assertEqual(curve.at(depth), integrate(reverse, depth))
        self.assertEqual(curve.at(Q(4)), 15000)
        with self.assertRaises(ValueError):
            curve.at(Q(6))

    def test_exact_sign_crossing_and_origin_limit(self):
        data = [(Q(0), Q(0)), (Q(1), Q(-3)), (Q(2), Q(1)), (Q(3), Q(0)), (Q(4), Q(0))]
        p = profile(data)
        self.assertEqual(p, summarize(*zip(*data)))
        self.assertEqual(p["mean_gap_range_mV"], [-3, Q(1, 2)])
        self.assertEqual(p["sign_fractions"], {"positive": Q(5, 16), "negative": Q(7, 16), "equal": Q(1, 4)})

    def test_changing_reference_reallocates_but_preserves_terminal_gap(self):
        first = decompose(Q(10), [Q(40), Q(39)], [Q(39500), Q(38600)])
        second = decompose(Q(10), [Q(40), Q(39)], [Q(39500), Q(38800)])
        self.assertEqual(first["terminal_gap_mV"], second["terminal_gap_mV"])
        self.assertEqual(first["rest_reference_gap_mV"], 90)
        self.assertEqual(second["rest_reference_gap_mV"], 70)
        self.assertEqual(second["residual_gap_mV"] - first["residual_gap_mV"], 20)
