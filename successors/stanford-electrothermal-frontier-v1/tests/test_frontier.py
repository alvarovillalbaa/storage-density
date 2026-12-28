from fractions import Fraction as Q
import unittest

from audit_frontier import endpoints, sweep
from frontier import Limit, at_budget, at_power, caps, compare, prefix


class ExactFrontierTests(unittest.TestCase):
    def test_horizon_is_clipped_and_opening_temperature_error_cancels(self):
        trace = [tuple(map(Q, r)) for r in [(7, 4, 1, 5), (9, 3, 1, 7)]]
        extrema = prefix(trace, Q(1), 1, Q(0), Q("0.5"))
        self.assertEqual(extrema, ((Q("3.5"), 1), (Q("3.5"), 1), (Q("1.25"), 1)))
        self.assertEqual(endpoints(trace, 1, Q(1), Q(0), Q("0.5"), Q(3))["extrema"], extrema)
        self.assertIsNone(prefix(trace, Q(1), 3, Q(0), Q(0)))

    def test_first_contact_before_end_excludes_boundary(self):
        trace = [tuple(map(Q, r)) for r in [(0, 4, 1, 5), (1, 3, 1, 7), (2, 4, 1, 7)]]
        extrema = prefix(trace, Q(1), 2, Q(0), Q(0))
        self.assertIsNone(caps(extrema, 2, Q(3)))
        power, surface = caps(extrema, 2, Q("2.9"))
        self.assertEqual((power, surface), (Limit(Q(3), False), Limit(Q(2), False)))
        self.assertIsNone(at_budget([(power, surface)], 2))
        self.assertIsNone(at_power([(power, surface)], 3))
        self.assertEqual(at_power([(power, surface)], 2), surface)

    def test_common_rate_not_equivalent_to_individual_choice(self):
        lo = Limit(Q(200), True), Limit(Q(2), True)
        hi = Limit(Q(300), True), Limit(Q(2), False)
        options = [{1: lo, 3: hi}, {1: hi, 3: lo}]
        result = compare([1, 3], options, [300], [2, 3])
        self.assertIsNone(result["one_rate"]["rise_floor_at_W_per_kg"]["300"])
        self.assertEqual(result["per_specimen"]["rise_floor_at_W_per_kg"]["300"], hi[1])
        for shared, name in [(True, "one_rate"), (False, "per_specimen")]:
            self.assertEqual(sweep(options, [1, 3], shared), result[name]["corners"])


if __name__ == "__main__":
    unittest.main()
