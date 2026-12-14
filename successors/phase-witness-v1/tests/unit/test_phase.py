"""Distinct pseudo-fluid phase fixtures,not the registered source-card matrix."""
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact,ROUND_UP
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import phase
import reference
import study
SAME={'species':{name:{'Tc_K':'800','pc_Pa':'5000000','acentric':'0.1'} for name in phase.SPECIES}}
DIFFERENT={'species':{'H2_g':{'Tc_K':'100','pc_Pa':'5000000','acentric':'0.1'},'O2_g':{'Tc_K':'200','pc_Pa':'5000000','acentric':'0.1'},'H2O_g':{'Tc_K':'800','pc_Pa':'5000000','acentric':'0.1'}}}
ZERO=[['0']*3 for _ in range(3)]

class PhaseTests(unittest.TestCase):
    def test_all_roots_and_Helmholtz_route(self):
        a=phase.state('640','850000',['1/3']*3,SAME,ZERO);b=reference.state('640','850000',['1/3']*3,SAME,ZERO)
        self.assertEqual(len(a['roots']),3);self.assertEqual(a['selected_index'],b['selected_index'])
        with localcontext(phase.context()):
            for x,y in zip(a['roots'],b['roots']):
                for key in ('Z','v_m3_mol','g_res_over_RT','mixing_G_over_RT'):self.assertLess(abs(x[key]-y[key]),D('1e-50'))
                self.assertEqual(x['mechanically_stable'],y['mechanically_stable'])
    def test_identical_components_TPD_is_KL_for_same_selected_branch(self):
        z=phase.recipe('0.5');a=phase.state('640','850000',z,SAME,ZERO);b=phase.state('640','850000',['0','0','1'],SAME,ZERO)
        with localcontext(phase.context()):self.assertLess(abs(phase.tpd(a,b,b['selected_index'])+phase.dec(F(z[2])).ln()),D('1e-70'))
    def test_same_composition_other_branch_cost(self):
        a=phase.state('640','850000',['1/3']*3,SAME,ZERO)
        for i,r in enumerate(a['roots']):
            if r['mechanically_stable'] and i!=a['selected_index']:self.assertGreater(phase.tpd(a,a,i),0)
        self.assertLess(abs(phase.tpd(a,a,a['selected_index'])),D('1e-70'))
    def test_exact_feasible_lever_and_species_conservation(self):
        z=phase.recipe('0.8');y=['0','0','1'];beta,r=phase.lever(z,y,'1/100');b=F(beta)
        self.assertTrue(0<b<1);self.assertEqual(sum(map(F,r)),1)
        self.assertTrue(all(b*F(d)+(1-b)*F(e)==F(c) for c,d,e in zip(z,y,r)))
    def test_constructive_fractionation_counterexample(self):
        z=phase.recipe('0.8');y=['0','0','1'];a=phase.state('640','2000000',z,DIFFERENT,ZERO);b=phase.state('640','2000000',y,DIFFERENT,ZERO);beta,q=phase.lever(z,y,'1/100');c=phase.state('640','2000000',q,DIFFERENT,ZERO)
        tpd=phase.tpd(a,b,b['selected_index']);delta=phase.split_delta(a,b,b['selected_index'],c,beta)
        self.assertLess(tpd,D('-1e-8'));self.assertLess(delta,D('-1e-8'))
        ar=reference.state('640','2000000',z,DIFFERENT,ZERO);br=reference.state('640','2000000',y,DIFFERENT,ZERO);cr=reference.state('640','2000000',q,DIFFERENT,ZERO)
        with localcontext(phase.context()):self.assertLess(abs(delta-reference.delta(ar,br,br['selected_index'],cr,beta)),D('1e-50'))
    def test_exactly_identical_split_has_no_gain(self):
        z=phase.recipe('0.5');a=phase.state('640','850000',z,SAME,ZERO);beta,q=phase.lever(z,z,'1/10');b=phase.state('640','850000',q,SAME,ZERO)
        self.assertLess(abs(phase.split_delta(a,a,a['selected_index'],b,beta)),D('1e-70'))
    def test_private_context(self):
        expected=phase.state('640','850000',['1/3']*3,SAME,ZERO);old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(study.encoded(phase.state('640','850000',['1/3']*3,SAME,ZERO)),study.encoded(expected));self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)
    def test_invalid_simplex_and_amount_fraction(self):
        for q in (['1','1','0'],['-1','1','1'],['0','0','0']):
            with self.assertRaises(ValueError):phase.composition(q)
        for f in ('0','1','-0.1'):
            with self.assertRaises(ValueError):phase.lever(phase.recipe('0.5'),['0','0','1'],f)
    def test_source_counts_and_strict_JSON(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        _,p,prior=study.sources();v=study.variants(p);ds=study.daughters(p);cases=study.cases(p,prior)
        self.assertEqual(len(ds),9);self.assertEqual(len(cases),3*5*7*4+63);self.assertEqual(3*5*7*9+63,1008);self.assertEqual(sum(9 if c['source']=='authored_bulk_recipe' else 10 for c in cases),4410)
if __name__=='__main__':unittest.main()
