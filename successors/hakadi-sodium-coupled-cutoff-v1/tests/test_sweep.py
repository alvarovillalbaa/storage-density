"""Verify both charge corners and right-open cutoff semantics."""

from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_cutoff import first_hits
from sweep import compact,corner,prefix_counts,shared_verdict


class SweepTests(unittest.TestCase):
    def test_margin_uses_both_matched_depth_cases(self):
        def matched(branch,q):
            work=q*(4-branch)
            return work,work
        first=lambda i:(Q(i),Q(4*i))
        second=lambda i:(Q(i),Q(3*i))
        self.assertEqual(corner(first,second,2,1,matched),(5,(3,3)))
        self.assertEqual(corner(first,second,1,2,matched),(-2,(-4,-4)))
        self.assertEqual(corner(first,second,1,1,matched),(1,(-1,-1)))

    def test_common_offset_union_can_confirm_both_orderings(self):
        rows=[(1,2,1,1,2,2),(1,2,-2,-2,-1,-1)]
        prefix=prefix_counts(rows)
        self.assertEqual(shared_verdict(prefix,0,1),("CHARGE_REACH",True))
        self.assertEqual(shared_verdict(prefix,0,2),("BOTH_ORDERS",True))

    def test_literal_first_hit_exact_equality_and_rebounds(self):
        rows=[(0,10,1),(1,8,1),(2,9,1),(3,7,1)]
        self.assertEqual(first_hits(rows,7,10),[3,1,1,0])

    def test_half_open_compression_keeps_last_endpoint(self):
        a,b=("CHARGE_REACH",True),("VOLTAGE",True)
        sections=compact(0,[a,a,b])
        self.assertEqual(sections["left_closed_right_open"],[[0,2,"CHARGE_REACH",True]])
        self.assertEqual(sections["upper_endpoint"],list(b))
