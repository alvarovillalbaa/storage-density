from fractions import Fraction as Q
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from monotone_audit import independent_empty, verify_trajectory
from monotone_fit import constraints, fit, slope_box
from monotone_source import HERE, cases, reader


class DeclineTests(unittest.TestCase):
    def setUp(self):
        self.protocol = reader.load(HERE/'protocol.json')
        self.prior = [('-101/100',[]),('-99/100',[])]
        self.rest = SimpleNamespace(recovering=True,midpoint=(Q(0),Q(0)),
                                    samples=[(4,Q(9),Q(0)),(3,Q(4),Q(0))])

    def fit(self, trend):
        active = SimpleNamespace(recovering=False,midpoint=(Q(0),Q(0)),
                                 samples=[(i,Q(t),Q(v)) for i,(t,v) in enumerate(zip([0,1,4],trend))])
        budget,scale = Q(1,100),1 << self.protocol['proof_bits']
        inner,outer = (constraints(active,self.rest,[],budget,scale,choice) for choice in (True,False))
        result = fit(self.protocol,self.prior,active,self.rest,[],budget,['0','0'],inner,outer)
        return result,active

    def test_variable_rate_supplies_path_at_a_fixed_history(self):
        result,active = self.fit([0,-2,-4])
        self.assertEqual(result['status'],'COMPATIBLE')
        self.assertEqual(result['rate_upper_V_per_s'],Q(97,100))
        _,_,audit = reader.parent_modules()
        self.assertEqual(verify_trajectory(active,self.rest,[],Q(1,100),slope_box(self.prior),
                                           result,audit,self.protocol['audit_bits']),5)
        self.assertTrue(result['lower_supports'])

    def test_added_decline_cannot_create_a_rise(self):
        result,_ = self.fit([0,0,-4])
        self.assertEqual(result['status'],'EXCLUDED')
        self.assertEqual(result['supports'],[('active',0,1)])

    def test_independent_checker_detects_degenerate_feasible_segment(self):
        rows = [(-1,0,Q(0)),(1,0,Q(1)),(0,-1,Q(0)),(0,1,Q(0))]
        self.assertFalse(independent_empty(rows))
        self.assertTrue(independent_empty(rows+[(0,1,Q(-1))]))

    def test_real_source_admission_and_digests(self):
        meta,prior,active,rest,clocks,earlier = next(cases(self.protocol))
        self.assertEqual(meta['budget_V'],earlier['budget_V'])
        low,high = slope_box(prior)
        for entry in earlier['midpoint_fits']:
            witness = entry['witness']
            if witness:
                magnitude = -Q(witness['shared_slope_V_per_sqrt_s'])
                self.assertLessEqual(low,magnitude)
                self.assertLessEqual(magnitude,high)
        self.assertTrue(active.samples and rest.samples and clocks)

