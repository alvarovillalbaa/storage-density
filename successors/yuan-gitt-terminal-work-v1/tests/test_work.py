from fractions import Fraction as Q
import unittest

from audit_work import pulse
from work import at_charge, paired_work


def row(index, voltage, capacity, energy):
    return [str(index), "CC Chg", "", "", "3", "0.1", str(voltage), str(capacity), str(energy)]


class TerminalWorkTests(unittest.TestCase):
    def test_literal_boundary_and_interpolation(self):
        rows = [row(10, 3, 0, 0), row(11, 4, "0.1", "0.35"), row(12, 4, "0.2", "0.75")]
        self.assertEqual(at_charge(rows, Q("0.15")), (Q("0.55"), [11, 12]))
        self.assertEqual(at_charge(rows, Q("0.1")), (Q("0.35"), [11, 11]))

    def test_no_extrapolation_or_hidden_origin(self):
        rows = [row(10, 3, 0, 0), row(11, 4, "0.1", "0.35")]
        for value in (Q(-1), Q(1)):
            with self.assertRaisesRegex(ValueError, "outside the logged pulse"):
                at_charge(rows, value)

    def test_audit_uses_literal_pulse_quadrature(self):
        rows = [row(10, 3, 0, 0), row(11, 4, "0.1", "0.36"), row(12, 4, "0.2", "0.76")]
        stop, capacity, energy, integral, cuts = pulse(rows, {Q("0.15")}, "charge")
        self.assertEqual((stop, capacity, energy, integral), (12, Q("0.2"), Q("0.76"), Q("0.75")))
        self.assertEqual(cuts[Q("0.15")], (Q("0.56"), [11, 12]))

    def test_equal_charge_mean_voltage_gap_and_ratio(self):
        r = paired_work(Q("0.01"), Q("0.04"), Q("0.039"))
        self.assertEqual(r["terminal_work_ratio"], Q(39, 40))
        self.assertEqual(r["mean_voltage_gap_mV"], 100)
        self.assertEqual(r["matched_mAh"], 10)


if __name__ == "__main__":
    unittest.main()
