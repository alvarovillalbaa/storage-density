from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_pulse import split_bounds
from enclosure import Range, box, interp, lower_bound, score
from pulse import CHARGE, static_profile


class PulseTransferTest(unittest.TestCase):
    def test_static_coordinate_trapezoid(self):
        q, values = static_profile([(0, 40000, 15000), (100, 39000, 20000), (210, 38000, 20000)])
        self.assertEqual(q, [0, 3500000, 7900000])
        self.assertEqual(values[1], (39000, 20000))

    def test_interval_checks_interior_knot_and_fractional_endpoint(self):
        v = Range(([0, 3, 6, 9], [(40000,0), (44000,10000), (42000,-10000), (41000,0)]),
                  Q(1,10), (1,8))
        self.assertEqual(v.at(Q(3,2)), Q(17,4))
        self.assertEqual(v.interval(1,7), (Q(41,10), Q(9,2)))
        self.assertEqual(interp([Q(1,2), Q(3,2)], [Q(0),Q(2)], Q(3,4)), Q(1,2))

    def test_fixed_shifts_attain_half_range_with_free_bias(self):
        a = Range(([0,1,2], [(40000,0),(41000,0),(42000,0)]), Q(0), (0,2))
        b = Range(([0,1,2], [(38000,0),(38000,0),(38000,0)]), Q(0), (0,2))
        anchors = [(0,a,b),(2,a,b)]
        s = score(anchors, (Q(0),))
        self.assertEqual(s["bias_V"], Q(3,10))
        self.assertEqual(s["maximum_residual_V"], Q(1,10))
        self.assertEqual(lower_bound(anchors, [(Q(0),Q(0))]), Q(1,10))
        self.assertEqual(b.at(Q(1,CHARGE)*CHARGE), Q(19,5))

    def test_independent_box_decoder(self):
        radius = Q(1,20)
        self.assertEqual(box(radius, 2, "1001"), split_bounds("1001", radius, 2))
        self.assertEqual(box(radius, 1, "101")*2, split_bounds("101", radius, 1))
