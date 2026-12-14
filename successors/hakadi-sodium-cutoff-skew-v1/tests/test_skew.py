"""Analytic fixtures for half-open skew thresholds."""

from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_skew import first_bad_x
from run_skew import first_skew


class SkewTests(unittest.TestCase):
    def test_failure_at_limit_is_open(self):
        self.assertEqual(first_skew(0,6,lambda x,y:x-y>=3),(2,False,[Q(3),Q(1,2)]))
        self.assertEqual(first_bad_x(0,6,1,lambda x,y:x-y>=3),4)

    def test_zero_gap_can_be_open_or_attained(self):
        self.assertEqual(first_skew(0,5,lambda x,y:x>y),(0,False,[Q(1),Q(1,2)]))
        self.assertEqual(first_skew(0,5,lambda x,y:x>=y),(0,True,[Q(0),Q(0)]))

    def test_no_failure_in_box(self):
        self.assertEqual(first_skew(1,3,lambda x,y:False),(None,False,None))
