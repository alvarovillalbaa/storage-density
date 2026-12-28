import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_budget import center_traces, search, zero_fit


class AlignmentBudgetTests(unittest.TestCase):
    def test_equality_attains_largest_anchored_endpoint(self):
        result = search("negative_edge_anchored", Q(1), Q(1,8), Q(1),
                        lambda lo,hi: {"minimum_V": (hi-lo,hi-lo)})
        self.assertEqual(result["best_attained_edge_Ah"], 0)
        self.assertEqual(result["first_excluded_edge_Ah"], Q(1,8))
        self.assertEqual(result["probes"][2]["decision"], "attained")

    def test_infeasible_zero_width_and_unresolved_are_distinct(self):
        for lo,hi in [(2,3),(0,3)]:
            result = search("nominal_symmetric", Q(1), Q(1,8), Q(1),
                            lambda *_: {"minimum_V": (lo,hi)})
            self.assertIsNone(result["best_attained_edge_Ah"])
            self.assertEqual(result["first_excluded_edge_Ah"], 0 if lo else None)
            self.assertEqual(result["unresolved_stop"], lo == 0)

    def test_recenter_moves_only_static_charge_and_keeps_affine_error(self):
        x = tuple(map(Q,(0,1,2,3)))
        zero = (Q(0),)*4
        pulse = (x,zero)
        role = ((x,x,zero),(x,zero,zero),pulse,Q(0))
        centered, radius = center_traces(role,Q(0),Q(1))
        self.assertIs(centered[2],pulse)
        self.assertEqual(centered[0][0][0], -Q(1,2))
        self.assertEqual(zero_fit([Q(1),Q(2)],centered,radius)["minimum_V"], [Q(1,2),Q(1,2)])


if __name__ == "__main__":
    unittest.main()
