from fractions import Fraction as Q
import unittest

from voltage_profile import Profile, cutoff_error, prediction, voltage_error


class TestProfiles(unittest.TestCase):
    def test_cutoff_first_passage_and_censoring(self):
        p = Profile((Q(0), Q(1), Q(2)), (Q(4), Q(2), Q(4)))
        self.assertEqual(p.crossing(Q(3)), ("crossed", Q(1, 2)))
        self.assertEqual(p.work(Q(1, 2)), Q(7, 4))
        self.assertEqual(p.crossing(Q(2)), ("crossed", Q(1)))
        self.assertEqual(p.crossing(Q(1)), ("right_censored", None))
        self.assertEqual(p.crossing(Q(4)), ("initial_at_or_below", Q(0)))
        with self.assertRaises(ValueError):
            p.at(Q(3))

    def test_signed_and_absolute_work_are_distinct(self):
        p = Profile((Q(0), Q(1)), (Q(4), Q(2)))
        o = Profile((Q(0), Q(1), Q(2)), (Q(3), Q(3), Q(1)))
        result = voltage_error(p, o)
        self.assertEqual(result["MAE_V"], Q(1, 2))
        self.assertEqual(result["signed_common_Wh"], Q(0))
        scores = cutoff_error(p, o, Q(5, 2))
        self.assertEqual(scores["signed_Ah"], Q(-1, 2))
        self.assertEqual(scores["signed_Wh"], Q(-5, 4))
        self.assertEqual(scores["common_voltage_Wh"], Q(3, 16))
        self.assertEqual(scores["charge_reach_Wh"], Q(-23, 16))

    def test_correction_uses_donor_residual_and_support(self):
        def flat(v, end=2):
            return Profile((Q(0), Q(end)), (Q(v), Q(v)))

        anchors = {"target": (flat(5), flat(4)), "donor": (flat(6), flat(4))}
        p = prediction(anchors, {"donor": flat(5, 1)}, "target", Q(1, 4))
        self.assertEqual(p["local_affine"].at(Q(1)), Q(19, 4))
        self.assertEqual(p["donor_corrected"].at(Q(1)), Q(17, 4))
        self.assertEqual(p["donor_mean"].at(Q(1)), Q(5))
        self.assertEqual({v.charge[-1] for v in p.values()}, {Q(1)})
