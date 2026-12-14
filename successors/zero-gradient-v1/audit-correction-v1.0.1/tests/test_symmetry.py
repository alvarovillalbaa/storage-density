"""Exact algebra behind the isolated audit correction."""
from fractions import Fraction as Q
import unittest


class Symmetry(unittest.TestCase):
    def test_exact_half_fraction_for_arbitrary_binodals(self):
        for a in [Q(1,1000),Q(1,10),Q(3,7),Q(499,1000)]:
            self.assertEqual((1-a-Q(1,2))/(1-2*a),Q(1,2))
    def test_offcenter_fraction_keeps_mean_information(self):
        a=Q(1,10)
        self.assertEqual((1-a-Q(3,10))/(1-2*a),Q(3,4))
        self.assertNotEqual((1-a-Q(3,10))/(1-2*a),Q(1,2))


if __name__=='__main__': unittest.main()
