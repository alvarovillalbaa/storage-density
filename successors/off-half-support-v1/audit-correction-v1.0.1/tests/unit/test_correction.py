"""Regression controls for the exact first containment refusal."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parents[2];sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
import support_math as primary
import support_audit as original
import corrected_support_audit as corrected

class CorrectionTests(unittest.TestCase):
    def nested(self,m):
        lo,hi=primary.curvature(m);a,b=corrected.curvature(m);self.assertLessEqual(lo,a);self.assertLessEqual(b,hi)
    def test_01_first_failed_mean(self):
        m=Q(11,20);lo,hi=primary.curvature(m);a,b=original.curvature(m)
        self.assertFalse(lo<=a<=b<=hi);self.assertLessEqual(max(lo,a),min(hi,b));self.nested(m)
    def test_02_second_failed_mean(self):self.nested(Q(3,5))
    def test_03_reflected_near_center(self):
        for m in [Q(9,20),Q(11,20),Q(49,100),Q(51,100)]:self.nested(m)
    def test_04_reciprocal_log_identity(self):
        for x in [Q(9,11),Q(2,3),Q(99,100),Q(1,99)]:
            a,b=corrected.log_interval(x);c,d=corrected.log_interval(1/x);self.assertEqual((a,b),(-d,-c))
    def test_05_narrow_versioned_change(self):
        old=(HERE.parent/'support_audit.py').read_text().replace('Separate power-of-four logarithm series and direct support certificates.','Versioned reciprocal-first power-of-four certificate audit.')
        expected=old.replace('    exponent=0\n','    if x<1:\n        a,b=log_interval(1/x);return -b,-a\n    exponent=0\n')
        self.assertEqual((HERE/'corrected_support_audit.py').read_text(),expected)
    def test_06_every_original_mean(self):
        for m in map(Q,['1/100','1/20','1/10','3/20','1/5','1/4','3/10','7/20','2/5','9/20','1/2','11/20','3/5','13/20','7/10','3/4','4/5','17/20','9/10','19/20','99/100']):self.nested(m)

if __name__=='__main__':unittest.main()
