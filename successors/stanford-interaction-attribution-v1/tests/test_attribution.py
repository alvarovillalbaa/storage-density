from fractions import Fraction as Q
import unittest

from attribution import Endpoint, dominance_range, endpoint, matched_charge, mean_range, split
from run import bind, load, HERE


class AttributionTests(unittest.TestCase):
    def setUp(self):
        parent, _, _ = bind(load(HERE / "protocol.json"))
        self.chord = parent.Chord.make

    def test_reach_can_dominate_a_voltage_term_with_opposite_sign(self):
        corners = [Endpoint("crossed", Q(q), Q(q * v))
                   for q, v in ((10, 4), (9, 4), (8, 4), (5, 5))]
        record = split(corners)
        self.assertEqual(record["reach_Wh"], Q("9.9"))
        self.assertEqual(record["voltage_Wh"], Q("-6.1"))
        self.assertEqual(record["error_Wh"], Q("3.8"))
        self.assertTrue(record["reach_dominates"])

    def test_zero_and_censored_endpoints_do_not_invent_means(self):
        curve = self.chord((Q(0), Q(1)), (Q(4), Q(3)))
        zero = endpoint(curve, Q(4))
        censored = endpoint(curve, Q(2))
        self.assertEqual(split([zero] * 4)["status"], "zero_stop")
        self.assertEqual(split([censored] * 4)["status"], "right_censored")
        self.assertEqual(matched_charge([curve] * 4, [zero] * 4)["status"], "zero_stop")
        self.assertEqual(dominance_range([curve] * 4, [(zero, censored)] * 4)["status"], "right_censored")

    def test_monotone_mean_bounds_and_shared_prefix(self):
        curve = self.chord((Q(0), Q(2), Q(4)), (Q(5), Q(4), Q(3)))
        early, late = endpoint(curve, Q(4)), endpoint(curve, Q(3))
        self.assertEqual(mean_range(curve, early, late), ((Q(4), Q("4.5")), "monotone_mean"))
        report = dominance_range([curve] * 4, [(early, late)] * 4)
        self.assertEqual(report["reach_to_voltage_ordering_ratio_box"], [Q(16, 81), Q(81, 16)])
        match = matched_charge([curve] * 4, [early, late, late, late])
        self.assertEqual(match["shared_Ah"], 2)
        self.assertEqual(match["predicted_minus_observed_V"], 0)

    def test_rebound_uses_conservative_quotient(self):
        curve = self.chord(tuple(map(Q, (0, 1, 2, 3))), tuple(map(Q, (4, 3, 6, 2))))
        early, late = endpoint(curve, Q(3)), endpoint(curve, Q(2))
        (lower, upper), method = mean_range(curve, early, late)
        self.assertEqual(method, "energy_charge_box")
        self.assertLessEqual(lower, curve.work(2) / 2)
        self.assertGreaterEqual(upper, curve.work(2) / 2)


if __name__ == "__main__":
    unittest.main()
