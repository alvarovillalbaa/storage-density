from decimal import Decimal as D, localcontext
import unittest

from thermal import Trace, estimate, fit


class ThermalTests(unittest.TestCase):
    def test_linear_interpolation_keeps_first_sample_origin(self):
        trace = Trace((D(0), D(60)), (D(25), D(28)), D(5))
        self.assertEqual(trace.at(30), D("26.5"))
        with self.assertRaises(ValueError):
            trace.at(61)

    def test_recover_heat_source_and_shared_rate_laws_at_1C(self):
        with localcontext() as ctx:
            ctx.prec = 48
            times = tuple(range(0, 301, 30))
            temps = tuple(estimate(D(27), 25, t, 300, D(".003")) for t in times)
            trace = Trace(times, temps, D(5))
            card = fit(trace, 25, 30, [150, 300, 600, None])
            self.assertEqual(card["tau_s"], 300)
            self.assertLess(abs(card["source_K_per_s"] - D(".003")), D("1e-42"))
            self.assertEqual(card["calibration_targets"], 10)
            for multiplier in (1, 3, 9):
                self.assertEqual(estimate(D(27), 25, 0, 300, card["source_K_per_s"] * multiplier), D(27))

    def test_no_cooling_case_and_positive_heat_constraint(self):
        increasing = Trace((0, 30, 60), (D(24), D(25), D(26)), D(5))
        card = fit(increasing, 25, 30, [150, None])
        self.assertIsNone(card["tau_s"])
        self.assertEqual(estimate(D(24), 25, 60, None, card["source_K_per_s"]), D(26))
        decreasing = Trace((0, 30, 60), (D(24), D(23), D(22)), D(5))
        self.assertEqual(fit(decreasing, 25, 30, [None])["source_K_per_s"], 0)
