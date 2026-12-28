from collections import namedtuple
from fractions import Fraction as Q
import unittest

from meter import integrate, recovery


Reading = namedtuple("Reading", ("test_s", "volts", "current"))


class MeterTests(unittest.TestCase):
    def test_affine_product_with_current_and_voltage_slopes(self):
        samples = [Reading(Q(30), Q(3), Q(1)), Reading(Q(3630), Q(4), Q(2))]
        values = integrate(samples, "test_s", 3600)
        self.assertEqual((values["Ah"], values["Wh"]), (Q(3, 2), Q(16, 3)))

    def test_duplicate_and_missing_active_support(self):
        start = Reading(Q(5), Q(3), Q(1))
        with self.assertRaises(ValueError):
            integrate([start, start], "test_s", 31)
        with self.assertRaises(ValueError):
            integrate([start, start._replace(test_s=50)], "test_s", 31)

    def test_recovery_factors_use_charge_weighted_volts(self):
        value = recovery({"Ah": Q(2), "Wh": Q(6)}, {"Ah": Q(5, 2), "Wh": Q(10)})
        self.assertEqual(value["ratio"], Q(3, 5))
        self.assertEqual(value["coulomb_ratio"], Q(4, 5))
        self.assertEqual(value["voltage_ratio"], Q(3, 4))
