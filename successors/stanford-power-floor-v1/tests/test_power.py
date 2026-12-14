from decimal import Decimal as D
import unittest

from audit import stop_times
from run import leads, services, summarize


class PowerFloorTests(unittest.TestCase):
    def test_power_root_precedes_voltage_and_uses_quadratic_power(self):
        trace = [(10, 5, 5), (14, 3, 1)]
        duration, work = services(trace, 1, 3, 0, [12])[0]
        self.assertAlmostEqual(duration, 2)
        self.assertAlmostEqual(work, 2 * (25 + 4 * 18 + 12) / 21600)
        decimal_trace = [tuple(map(D, sample)) for sample in trace]
        audited = stop_times(decimal_trace, D(1), D(3), D(0), [12])[12]
        self.assertEqual(audited[0], 2)
        self.assertAlmostEqual(float(audited[1]), work)

    def test_power_touch_stays_final_after_rebound(self):
        trace = [(0, 4, 2), (2, 4, 1), (4, 4, 2), (6, 2, 2)]
        first, voltage, immediate = services(trace, 1, 3, 0, [4, 0, 8])
        self.assertEqual(first[0], 2)
        self.assertEqual(voltage[0], 5)
        self.assertEqual(immediate, [0, 0])

    def test_opposite_slopes_and_voltage_offset(self):
        trace = [(0, 5, 2), (2, 4, 2.5), (4, 2, 1)]
        lower = services(trace, 1, 3, -0.1, [9.7])[0]
        upper = services(trace, 1, 3, 0.1, [9.7])[0]
        self.assertGreater(lower[0], 2)
        self.assertGreater(upper[0], lower[0])
        self.assertGreater(upper[1], lower[1])
        with self.assertRaisesRegex(ValueError, "outside the recorded trace"):
            services(trace[:2], 1, 3, 0, [9.7])

    def test_rate_maximum_preserves_offset_specific_winner(self):
        identities = {"one": ("A", 1, 5, 1), "three": ("A", 1, 5, 3)}
        cases = {"one": [[[1, 1]], [[2, 4]], [[3, 7]]], "three": [[[1, 2]], [[1, 3]], [[1, 4]]]}
        point = summarize(cases, identities, [0], 1e-8)[5]["points"][0]["A"]
        self.assertEqual((point["minimum_lower"], point["median_nominal"], point["maximum_upper"]), (2, 4, 7))

    def test_interval_uses_stricter_cross_endpoints(self):
        left = {"A": {"minimum_lower": 11, "maximum_upper": 13},
                "B": {"minimum_lower": 7, "maximum_upper": 10}}
        right = {"A": {"minimum_lower": 8, "maximum_upper": 9},
                 "B": {"minimum_lower": 2, "maximum_upper": 4}}
        self.assertEqual(leads(left, left, 0), [["A", "B"]])
        self.assertEqual(leads(right, right, 0), [["A", "B"]])
        self.assertEqual(leads(right, left, 0), [])


if __name__ == "__main__":
    unittest.main()
