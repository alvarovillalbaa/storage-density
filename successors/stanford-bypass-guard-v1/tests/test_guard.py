from fractions import Fraction as Q
from types import SimpleNamespace
import unittest

from guard import envelope, first_jump_ceiling, tail_work


class GuardTests(unittest.TestCase):
    def test_upper_voltage_checks_interior_knots_and_possible_first_cells(self):
        def path(points):
            profile = SimpleNamespace(charge=tuple(points),
                                      at=lambda q: points.get(q, Q(0)))
            return SimpleNamespace(profile=profile)
        cells = {1: path({0:4,1:3,2:2}), 2: path({0:4,1:6,2:3}), 3: path({0:4,1:4,2:2})}
        self.assertEqual(first_jump_ceiling(cells,{1:0,2:1,3:2},{1:2,2:2,3:2}),10)

    def test_direct_tail_uses_only_after_late_fixed_stop(self):
        cells = {k: SimpleNamespace(work=lambda q: 4*q) for k in (1,2)}
        early = {"segments":[{"active_cells":(1,2),"from_Ah":Q(0),"through_Ah":Q(1,2)},
                             {"active_cells":(2,),"from_Ah":Q(1,2),"through_Ah":Q(2)}],
                 "net_work_Wh":Q(17,2)}
        late = {"net_work_Wh":Q(14)}
        first, last = {"net_work_Wh":Q(4)}, {"net_work_Wh":Q(8),"through_Ah":Q(1)}
        result = envelope(cells,first,last,early,late,Q(1),Q(1),Q(3))
        self.assertEqual(result["paired_gain_Wh"],[3,10])
        self.assertEqual(result["class"],"guaranteed_gain")
        self.assertEqual(tail_work(cells,early,Q(2),Q(1)),0)

    def test_bus_threshold_can_prove_exact_zero_with_distinct_prefix_work(self):
        early = {"segments":[],"net_work_Wh":Q(0)}
        late = {"segments":[],"net_work_Wh":Q(2),"through_Ah":Q(1,2)}
        result = envelope({},early,late,early,late,Q(4),Q(0),Q(4))
        self.assertEqual(result["paired_gain_Wh"],[0,0])
        self.assertEqual(result["class"],"zero_gain")


if __name__ == "__main__":
    unittest.main()
