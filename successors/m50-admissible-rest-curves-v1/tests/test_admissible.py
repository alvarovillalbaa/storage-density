from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_admissible import possible
from admissible import feasible_charge, minimum, range_gap


def row(charge, voltage):
    return (Q(charge), Q(charge)), {60: Q(voltage), 180: Q(voltage)}


class AdmissibleTests(unittest.TestCase):
    def setUp(self):
        self.train, self.test = ("a", "b"), ("x",)
        self.fixed = {"a": (Q(0), Q(0)), "b": (Q(0), Q(10))}

    def checked_fit(self, data, train_eps, test_eps, span=Q(0), fixed=None):
        fixed = self.fixed if fixed is None else fixed
        fit = feasible_charge(data, self.train, self.test, span, Q(2), train_eps, test_eps, fixed)
        self.assertEqual(fit is not None, possible(data, self.train, self.test, train_eps, test_eps, span, Q(2), fixed))
        return fit

    def test_range_exclusion_divides_allowance_between_train_and_test(self):
        data = {"a": row(0, 10), "b": row(10, 0), "x": row(5, 15)}
        self.assertEqual(range_gap(data, self.train, self.test), Q(5))
        self.assertIsNone(self.checked_fit(data, Q(1), Q(3)))
        self.assertIsNotNone(self.checked_fit(data, Q(1), Q(4)))

    def test_bands_touch_without_a_charge_order_constraint(self):
        data = {"a": row(0, 0), "b": row(10, 2), "x": row(5, 1)}
        self.assertIsNone(self.checked_fit(data, Q(1, 2), Q(10)))
        self.assertIsNotNone(self.checked_fit(data, Q(1), Q(0)))

    def test_free_support_enumeration_finds_an_offset_inside_hull(self):
        data = {"a": row(0, 0), "b": row(10, 0), "x": row(12, 0)}
        self.assertIsNone(self.checked_fit(data, Q(0), Q(0), fixed={}))
        fit = self.checked_fit(data, Q(0), Q(0), span=Q(3), fixed={})
        self.assertLessEqual(fit["x"]["charge_mAh"], fit["b"]["charge_mAh"])
        self.assertIsNotNone(self.checked_fit(data, Q(0), Q(0), span=Q(3)))

    def test_opposite_support_constraints_can_exclude_two_discharge_paths_jointly(self):
        train = {"a": row(2, 0), "b": row(12, 0)}
        test = {"x": row(1, 0), "y": row(13, 0)}
        fixed = {"a": (Q(0), Q(2)), "b": (Q(0), Q(12))}
        for name, reading in test.items():
            self.assertTrue(possible(train | {name: reading}, train, [name], Q(0), Q(0), Q(1), Q(2), fixed))
        self.assertFalse(possible(train | test, train, test, Q(0), Q(0), Q(1), Q(2), fixed))
        self.assertIsNone(feasible_charge(train | test, train, test, Q(1), Q(2), Q(0), Q(0), fixed))

    def test_minimum_marks_inclusive_analytic_floor_and_excluded_low(self):
        exact = minimum(lambda h: {} if h >= 2 else None, Q(2), Q(4), Q(1, 64))
        self.assertTrue(exact["lower_inclusive"])
        bracket = minimum(lambda h: {} if h >= 2 else None, Q(0), Q(4), Q(1, 64))
        self.assertFalse(bracket["lower_inclusive"])
        self.assertLess(bracket["halfwidth_mV"][0], Q(2))
        self.assertEqual(bracket["halfwidth_mV"][1], Q(2))
