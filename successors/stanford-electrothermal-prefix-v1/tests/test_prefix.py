from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import unittest

from audit import root_power
from kernel import electrical_curve, first_service, first_zero_or_negative, loss_bounds, power_contact, surface_contacts


class FirstContactTests(unittest.TestCase):
    def test_initial_equality_is_an_immediate_touch(self):
        trace = [(Q(4), Q(3), Q(1), Q(20)), (Q(5), Q(4), Q(1), Q(21))]
        curve = electrical_curve(trace, Q(1), Q(0))
        voltage = first_zero_or_negative([Q(0), Q(1)])
        power = power_contact(curve, Q(3), 52)
        self.assertEqual(first_service(trace, curve, {"voltage": voltage, "power": power}),
                         ([Q(0), Q(0)], [Q(0), Q(0)], ["power", "voltage"]))

    def test_power_root_and_exact_work(self):
        trace = [(Q(0), Q(4), Q(2), Q(20)), (Q(2), Q(3), Q(1), Q(20))]
        curve = electrical_curve(trace, Q(1), Q(0))
        event = power_contact(curve, Q(21, 4), 52)
        self.assertEqual(event, (1, Q(1, 2), Q(1, 2)))
        time, work, cause = first_service(trace, curve, {"power": event})
        self.assertEqual(time, [Q(1), Q(1)])
        self.assertEqual(work, [Q(79, 43200)]*2)
        self.assertEqual(cause, ["power"])

    def test_thermal_error_shares_its_first_reading(self):
        trace = [(Q(0), Q(4), Q(1), Q(20)), (Q(2), Q(4), Q(1), Q(22))]
        self.assertEqual(surface_contacts(trace, 2, Q(1, 4)),
                         [(1, Q(4, 5), Q(4, 5)), (1, Q(1), Q(1)), None])

    def test_independent_non_dyadic_power_root(self):
        records = [(0, 4, 2, 20), (10, 3, 1, 21)]
        curve = electrical_curve([tuple(map(Q, r)) for r in records], Q(1), Q(0))
        j, lo, hi = power_contact(curve, Q(5), 52)
        with localcontext() as ctx:
            ctx.prec = 76
            independent = root_power([tuple(map(D, r)) for r in records], D(0), D(5))
        self.assertEqual(j, independent[0])
        self.assertLess(lo, Q(independent[1]))
        self.assertLess(Q(independent[1]), hi)
        self.assertEqual(hi-lo, Q(1, 2**52))

    def test_loss_bounds_use_mixed_extremes_and_nonnegative_floor(self):
        self.assertEqual(loss_bounds([Q(5), Q(5)], [Q(5), Q(5)],
                                     [Q(7), Q(8)], [Q(2), Q(3)]), [Q(0), Q(6)])
