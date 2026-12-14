"""Controls for nesting, the unobserved first onset, and sign-sensitive refusals."""

from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from history import branch_coordinates, direction_survives, strips
from reader import Clock, parent_modules
from verify_history import bounds


class HistoryControls(unittest.TestCase):
    def test_tail_directions_and_independent_arithmetic(self):
        data,kernel,_ = parent_modules()
        clock = Clock(None,Q(-360),Q(-255),Q(-250))
        center = (Q(-1,2),Q(90))
        loaded = data.Branch(((0,Q(10),Q('3.71')),(1,Q(20),Q('3.705')),(2,Q(30),Q('3.7'))),
                             ((Q(-1),Q(90)),(Q(0),Q(90))),center,False)
        resting = data.Branch(((5,Q(120),Q('3.72')),(4,Q(110),Q('3.71')),(3,Q(100),Q('3.7'))),
                              ((Q(0),Q(90)),(Q(-1),Q(90))),center,True)
        scale = 1 << 54
        e = Q(1,1000)
        for branch in (loaded,resting):
            ends,_,_ = branch_coordinates(branch,(clock,),Q(2),scale)
            lo,hi = kernel.delta_bounds(*ends,0,2)
            lo0,hi0 = kernel.delta_bounds(*(kernel.coordinates(branch,t,scale) for t in branch.extremes),0,2)
            self.assertLessEqual(lo,lo0)
            self.assertGreaterEqual(hi,hi0)
            self.assertTrue(lo<lo0 if not branch.recovering else hi>hi0)
            report, = strips(branch,ends,[e],scale,outer=True)
            self.assertEqual(bounds(branch,report,e,Q(2),(clock,),86),[v for v,_ in report])

    def test_unbounded_direction_requires_negative_supported_slope(self):
        p = {'active':{'outer':[('-4',(0,1)),('-3',(0,1))]},
             'rest':{'outer':[('-2',(3,2)),('-1',(3,2))]}}
        self.assertTrue(direction_survives(p))
        p['rest']['outer'][1] = ('1',(3,2))
        self.assertFalse(direction_survives(p))


if __name__=='__main__':
    unittest.main()
