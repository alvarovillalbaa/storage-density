from fractions import Fraction as Q
import unittest

from run_inverse import parent
from audit_inverse import prove_maximum
from offsets import Observation
from reciprocal import maximize, maximum_branch


class InverseTests(unittest.TestCase):
    def test_active_cycle_caps_reciprocal(self):
        arcs = [(0, 1, Q(-1), Q(2)), (1, 0, Q(0), Q(0))]
        self.assertEqual(maximum_branch(arcs, 2, Q(1)), (Q(1, 2), (0, 0)))
        self.assertIsNone(maximum_branch([(0, 1, Q(1), Q(0)), arcs[1]], 2, Q(1)))

    def test_fixed_width_binds_shared_charge(self):
        rows = [Observation(0, 1, (Q(0), Q(0)), (Q(0), Q(0))),
                Observation(0, 2, (Q(10), Q(10)), (Q(1), Q(1))),
                Observation(1, 1, (Q(0), Q(0)), (Q(4), Q(4)))]
        answer = maximize(rows, False, Q(1), 2)
        self.assertEqual(answer["minimum_rate"], 4)
        table = [(0, 1, Q(10), Q(10), Q(3)), (0, 1, Q(0), Q(0), Q(4)),
                 (0, 0, Q(10), Q(10), Q(1))]
        self.assertGreater(prove_maximum(table, 2, Q(1), Q(1, 4)), 0)

    def test_same_file_certificate_needs_no_search(self):
        self.assertEqual(prove_maximum([(0, 0, Q(2), Q(2), Q(1))], 2, Q(1), Q(2)), 0)
