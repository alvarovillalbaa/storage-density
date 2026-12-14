from fractions import Fraction as Q
from itertools import product
import unittest

from audit_pool import dyadic, reachable
from intervals import compare, minimum_span, trend
from run_pool import charge_spread


class PoolTests(unittest.TestCase):
    def test_overlap_and_minimum_width(self):
        box=[(Q(1),Q(4)),(Q(5),Q(9)),(Q(3),Q(7))]
        self.assertEqual(minimum_span(box),(1,[4,5,4]))
        self.assertEqual(charge_spread(box),[1,8])
        r=compare(box,[(Q(1),Q(6)),box[1],box[2]],[4,16,32])
        self.assertEqual(r["constant_status"],"unresolved")
        self.assertEqual(r["constant_outer"],[5,6])

    def test_monotone_rate_matches_chain_propagation(self):
        cases=[(Q(a),Q(b)) for a in range(3) for b in range(a,3)]
        for box in product(cases,repeat=3):
            times=[4,8,10]
            for direction in ("nondecreasing","nonincreasing"):
                choose=trend(box,times,direction)
                if choose is None:
                    self.assertFalse(reachable(box,times,direction,None))
                else:
                    cap,_=choose
                    self.assertTrue(reachable(box,times,direction,cap))
                    if cap:
                        self.assertFalse(reachable(box,times,direction,cap,True))

    def test_binary_rational_charge_inputs(self):
        for x in [0.0,-1.001,0.001,76297.0]:
            self.assertEqual(dyadic(x.hex()),Q(x))


if __name__=="__main__":
    unittest.main()
