from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from drift import clip, fit_decline, necessary_decline
from source import reader


class DriftTests(unittest.TestCase):
    def test_polygon_retains_boundary_only(self):
        square = [(Q(0),Q(0)),(Q(1),Q(0)),(Q(1),Q(1)),(Q(0),Q(1))]
        line = clip(square,Q(1),Q(0),Q(0))
        self.assertEqual(set(line),{(0,0),(0,1)})
        self.assertEqual(clip(line,Q(-1),Q(0),Q(-1)),[])

    def test_pair_decline_floor(self):
        data,_,_ = reader.parent_modules()
        branch = data.Branch(((0,Q(1),Q(5)),(1,Q(4),Q(9,4))),((0,0),(0,0)),(0,0),False)
        parent = {'rest':{'outer':[('-2',[10,11]),('-1',[10,11])]}}
        lower = necessary_decline(branch,parent,Q(1,8),1<<12)
        self.assertEqual(lower['rate_V_per_s'],Q(1,6))
        self.assertEqual(lower['active_support'],[0,1])

    def test_exact_shared_slope_and_loaded_drift(self):
        data,_,_ = reader.parent_modules()
        active = data.Branch(tuple((i,Q(t),10-2*x-Q(t,10)) for i,(t,x) in enumerate(((1,1),(4,2),(9,3)))),
                             ((0,0),(0,0)),(0,0),False)
        rest = data.Branch(tuple((i+3,Q(20-i),10-2*x) for i,x in enumerate((1,2,3))),
                           ((0,0),(0,0)),(0,0),True)
        coordinates = [(x,x) for x in (1,2,3)]
        self.assertEqual(fit_decline(active,coordinates,rest,coordinates,Q(0),1),
                         {'rate_V_per_s':Q(1,10),'shared_slope_V_per_sqrt_s':Q(-2),
                          'active_offset_V':Q(10),'rest_offset_V':Q(10)})
