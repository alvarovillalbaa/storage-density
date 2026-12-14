"""Authored exact checks for equal slopes, mismatch and witness refusal."""

from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from audit import certificate
from data import Branch
from kernel import evaluate, strips


class SlopeCertificates(unittest.TestCase):
    def setUp(self):
        self.scale = 1 << 54
        self.budget = Q(1,10000)
        self.edges = (Q(0),Q(9))
        self.active = Branch(tuple((j,Q(j*j),4-Q(j,20)) for j in range(1,4)),
                             (self.edges,self.edges),self.edges,False)

    def rest(self, rate):
        # Choose square-root differences s with sqrt(t)=(9/s+s)/2
        # so that both exact roots and the resulting voltages are rational.
        points = tuple((10-i,((9/s+s)/2)**2,3+rate*s) for i,s in enumerate((Q(1),Q('1.5'),Q(2))))
        return Branch(points,(self.edges,self.edges),self.edges,True)

    def evaluate_rate(self, rate):
        rest = self.rest(rate)
        on = strips(self.active,[self.budget],self.scale)
        item, = evaluate(rest,[self.budget],self.scale,on)
        certificate(self.active,item['active'],self.budget,86)
        certificate(rest,item['rest'],self.budget,86)
        return item

    def test_shared_slope_and_separate_intercepts(self):
        item = self.evaluate_rate(Q(-1,20))
        self.assertEqual(item['status'],'ALL_TIMINGS')
        self.assertEqual(Q(item['shared_slope']),Q(-1,20))

    def test_both_branches_fit_and_shared_slope_is_excluded(self):
        item = self.evaluate_rate(Q(1,10))
        self.assertEqual(item['status'],'EXCLUDED')
        self.assertTrue(item['slope_mismatch'])

    def test_audit_refuses_incorrect_slope(self):
        item = self.evaluate_rate(Q(-1,20))
        item['active']['midpoint_slope'] = '0'
        with self.assertRaisesRegex(ValueError,'voltage spread'):
            certificate(self.active,item['active'],self.budget,86)


if __name__ == '__main__':
    unittest.main()
