from fractions import Fraction as Q
import unittest

from run_joint import blocks, optimize
from audit_joint import stricter_exists
from offsets import Observation, forbidden, least_span


def observations():
    return [Observation(file, pulse, tuple(map(Q, charges)), (Q(slope), Q(slope)))
            for file, pulse, charges, slope in ((0, 1, (0, 1), 1), (0, 2, (1, 2), 1),
                                                (1, 1, (0, 0), 0), (1, 2, (2, 2), 0))]


class JointCurrentTests(unittest.TestCase):
    def test_exact_shared_increment(self):
        steps = blocks(observations(), 2)
        self.assertEqual(steps[:2], [(0, 2, 0, 1), (2, 3, 1, 1)])

    def test_pairwise_can_admit_an_impossible_collection_of_paths(self):
        rows = observations()
        self.assertEqual(least_span(forbidden(rows, Q(1), uncertain=True), 2)["span_mAh"], 0)
        span, x, _ = optimize(rows, 2, Q(0), Q(3), Q(3), rate=Q(1))
        self.assertEqual(span, 2)
        self.assertEqual(x[3] - x[2], 1)

    def test_inverse_keeps_the_same_charge_path(self):
        rows = observations()
        reciprocal, x, _ = optimize(rows, 2, Q(1, 3), Q(1), Q(0))
        self.assertEqual(reciprocal, Q(1, 2))
        self.assertEqual(x[:2], [0, 0])

    def test_independent_strict_perturbation_checks_both_parameter_roles(self):
        table = [(r.file, *r.charge, *r.slope) for r in observations()]
        self.assertFalse(stricter_exists(table, 2, Q(2), Q(1), compare_span=True)[0])
        self.assertTrue(stricter_exists(table, 2, Q(3), Q(1), compare_span=True)[0])
        self.assertFalse(stricter_exists(table, 2, Q(0), Q(2), compare_span=False)[0])
        self.assertTrue(stricter_exists(table, 2, Q(0), Q(3), compare_span=False)[0])
