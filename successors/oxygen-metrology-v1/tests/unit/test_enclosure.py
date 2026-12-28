"""T2 invented-fluid, monotonicity and outward arithmetic controls."""

import sys
import unittest
from decimal import Context,Decimal as D
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import enclosure as e
import reference as r
import study

DATA_TIER='T2'
CARD={'R_J_mol_K':'1','species':{
    'H2O_g':{'Tc_K':'1000','pc_Pa':'1000000','acentric':'0.3'},
    'O2_g':{'Tc_K':'200','pc_Pa':'1000000','acentric':'0.1'}}}


class T2MetrologyControls(unittest.TestCase):
    def test_tier(self):self.assertEqual(DATA_TIER,'T2')
    def test_rational_conversion(self):
        a=e.Arithmetic();lo,hi=a.q(F(1,3));self.assertLessEqual(F(lo),F(1,3));self.assertGreaterEqual(F(hi),F(1,3))
    def test_signed_product(self):
        a=e.Arithmetic();self.assertEqual(a.mul(a.box(-2,1),a.box(3,4)),(D(-8),D(4)))
    def test_positive_denominator(self):
        a=e.Arithmetic()
        with self.assertRaises(ValueError):a.div(a.q(1),a.box(0,1))
    def test_elementary_enclosures(self):
        a=e.Arithmetic();c=Context(prec=100)
        for op,name in ((a.sqrt,'sqrt'),(a.log,'ln'),(a.exp,'exp')):
            bound=op(a.q(2));truth=getattr(c,name)(D(2));self.assertLessEqual(bound[0],truth);self.assertGreaterEqual(bound[1],truth)
    def test_domain_refusals(self):
        k=e.Kernel(CARD)
        for args in ((499,500,10000,11000),(520,521,0,11000),(520,601,10000,11000)):
            with self.assertRaises(ValueError):k.water(*args)
    def test_water_attraction_decreases(self):
        k=e.Kernel(CARD);a=k.properties(k.o.q(520),'H2O_g');z=k.properties(k.o.q(521),'H2O_g');self.assertGreater(a[0],z[1])
    def test_dense_branch_certificate(self):
        k=e.Kernel(CARD);v=k.cell(520,521,10000,11000,0)
        self.assertGreater(F(v['derivative_polynomial_lower']),0);self.assertGreater(F(v['lower_pressure_margin_Pa']),0);self.assertGreater(F(v['upper_pressure_margin_Pa']),0)
    def test_independent_certificate(self):
        k=e.Kernel(CARD);v=k.cell(520,521,10000,11000,0);self.assertEqual(r.Reference(CARD).audit(v,0),70)
    def test_forged_branch_margin_refused(self):
        k=e.Kernel(CARD);v=k.cell(520,521,10000,11000,0);v['derivative_polynomial_lower']='1e20'
        with self.assertRaises(ValueError):r.Reference(CARD).audit(v,0)
    def test_forged_pressure_bracket_refused(self):
        k=e.Kernel(CARD);v=k.cell(520,521,10000,11000,0);v['lower_pressure_margin_Pa']='1e20'
        with self.assertRaises(ValueError):r.Reference(CARD).audit(v,0)
    def test_higher_interaction_changes_prediction(self):
        k=e.Kernel(CARD);a=k.cell(520,520,10000,10000,'-.05');z=k.cell(520,520,10000,10000,'.05')
        self.assertLess(D(a['k_Pa'][1]),D(z['k_Pa'][0]))
    def test_cache_preserves_exact_certificate(self):
        k=e.Kernel(CARD);a=k.water(520,521,10000,11000);self.assertIs(a,k.water(520,521,10000,11000))
    def test_exact_rectangle_coverage(self):
        cells=list(study.grid({'T_K_exact':'520','P_Pa_exact':'1000000'}))
        self.assertEqual(len(cells),256);self.assertEqual(len(set(cells)),256)
        area=sum((z-a)*(v-u) for a,z,u,v in cells)
        self.assertEqual(area,F(4*136000));self.assertEqual(min(c[0] for c in cells),518);self.assertEqual(max(c[1] for c in cells),522)
        self.assertEqual(min(c[2] for c in cells),932000);self.assertEqual(max(c[3] for c in cells),1068000)
    def test_aggregate_never_turns_overlap_into_pass(self):
        cells=[{'k_Pa':['7','11']}]
        self.assertEqual(study.aggregate(cells,10)['descriptive_screen'],'INDETERMINATE')
    def test_aggregate_strict_outside_and_boundary(self):
        self.assertEqual(study.aggregate([{'k_Pa':['6','7.9']}],10)['descriptive_screen'],'OUTSIDE_THROUGHOUT')
        self.assertEqual(study.aggregate([{'k_Pa':['8','12']}],10)['descriptive_screen'],'WITHIN_THROUGHOUT')


if __name__=='__main__':unittest.main()
