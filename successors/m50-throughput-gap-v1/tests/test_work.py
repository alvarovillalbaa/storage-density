from fractions import Fraction as Q
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from work import additional, aligned, curve, window


def sample(time, current, voltage):
    return SimpleNamespace(test_s=Q(time), current=Q(current), volts=Q(voltage))


def constant(ah, volts):
    return curve([sample(0, ah, volts), sample(3600, ah, volts)])


class WorkTests(unittest.TestCase):
    def test_signed_correction_and_clipped_bound(self):
        rows = [sample(0, 1, 2), sample(3600, 3, 4)]
        segments = curve(rows)
        full, bound = window(segments, Q(0), Q(2))
        self.assertEqual((full, bound, segments[0].correction), (Q(6), Q("1/3"), Q("1/3")))
        clipped, bound = window(segments, Q(0), Q("3/4"))
        simpson_half = (Q(2) + 4 * Q("15/4") + 6) / 12
        self.assertLessEqual(abs(clipped - simpson_half), bound)
        self.assertEqual(window(curve(rows, reverse=True), Q(0), Q(2)), (full, bound))

    def test_endpoint_remainders_and_exact_bands(self):
        charge = curve([sample(0, 2, 2), sample(3600, 2, 4)])
        discharge = constant(1, 2)
        quintiles = [Q(i, 5) for i in range(6)]
        bottom, top = [aligned(charge, discharge, name, quintiles) for name in ("bottom", "top")]
        self.assertEqual(bottom["shared_gap_Wh"], Q("1/2"))
        self.assertEqual(top["shared_gap_Wh"], Q("3/2"))
        self.assertEqual(bottom["unmatched_charge_Wh"], Q("7/2"))
        self.assertEqual(top["unmatched_charge_Wh"], Q("5/2"))

    def test_signed_geography_and_rate_decomposition(self):
        charge = constant(1, 4)
        high = curve([sample(0, 1, 1), sample(720, 1, 3), sample(3600, 1, 3)])
        low = constant(1, 3)
        quintiles = [Q(i, 5) for i in range(6)]
        comparison = additional(aligned(charge, high, "top", quintiles), aligned(charge, low, "top", quintiles))
        self.assertEqual(comparison["shared_additional_gap_Wh"], Q("1/5"))
        self.assertEqual(comparison["bottom_fifth_share"], 1)
        self.assertEqual(comparison["bottom_fifth_vs_uniform"], "above")
        self.assertEqual(comparison["bands"][0]["mean_voltage_term_Wh"], Q("1/5"))


if __name__ == "__main__":
    unittest.main()
