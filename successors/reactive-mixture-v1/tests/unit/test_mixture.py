"""Distinct pseudo-fluid and synthetic chemical-reference development fixtures."""
from copy import deepcopy
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact,ROUND_UP
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import mixture as m
import helmholtz as h
import study
CARD={'species':{'H2_g':{'Tc_K':'100','pc_Pa':'5000000','acentric':'0.12'},'O2_g':{'Tc_K':'200','pc_Pa':'4500000','acentric':'0.05'},'H2O_g':{'Tc_K':'400','pc_Pa':'6000000','acentric':'0.2'}}}
KIJ=[['0','0','0.03'],['0','0','0'],['0.03','0','0']]
ZERO={key:[D(0)]*3 for key in ('h0','s0','mu0')}

class MixtureTests(unittest.TestCase):
    def test_jet_known_gradient(self):
        with localcontext(h.context()):
            n=h.variable(2,0);T=h.variable(640,4);V=h.variable(3,3);v=n*n*T/V
            self.assertEqual(v.d[0],D(4)*640/3);self.assertEqual(v.d[4],D(4)/3);self.assertEqual(v.d[3],-D(4)*640/9)
    def test_mixture_thermodynamic_derivatives(self):
        with localcontext(h.context()):
            n=[D('.8'),D('.4'),D('1.2')];b=h.state(D(640),D(275000),n,CARD,KIJ)
        with localcontext(m.context()):
            a=m.state('640','275000',n,CARD,KIJ)
            for key in ('Z','v_m3_mol','g_res_J_mol','h_res_J_mol','s_res_J_mol_K'):self.assertLess(abs(a[key]-b[key]),D('1e-55'))
            self.assertTrue(all(abs(x-y)<D('1e-55') for x,y in zip(a['ln_phi'],b['ln_phi'])));self.assertLess(abs(b['pressure_from_A_Pa']-275000),D('1e-70'))
    def test_pure_limit_matches_frozen_pure_formula(self):
        with localcontext(m.context()):
            a=m.state('640','275000',[0,0,1],CARD,KIJ);old=m.parent('cubic-gas-thermodynamics-v1/eos.py')._state(D(640),D(275000),CARD['species']['H2O_g'])
            for key in ('Z','v_m3_mol','g_res_J_mol','h_res_J_mol','s_res_J_mol_K'):self.assertLess(abs(a[key]-D(old[key])),D('1e-45'))
            self.assertLess(abs(a['ln_phi'][2]-D(old['ln_phi'])),D('1e-55'))
    def test_homogeneous_amount_scaling(self):
        with localcontext(m.context()):
            a=m.thermo(640,275000,[D('.8'),D('.4'),D('1.2')],CARD,KIJ,ZERO);b=m.thermo(640,275000,[D('5.84'),D('2.92'),D('8.76')],CARD,KIJ,ZERO)
            self.assertLess(abs(a['eos']['Z']-b['eos']['Z']),D('1e-75'))
            self.assertLess(abs(b['G_total_J']/D('7.3')-a['G_total_J']),D('1e-65'))
    def test_equilibrium_two_routes_and_ideal_cubic(self):
        a=m.equilibrium('640','275000',CARD,KIJ,ZERO);b=h.equilibrium('640','275000',CARD,KIJ,ZERO);ideal=m.equilibrium('640','275000',CARD,KIJ,ZERO,True);delta=h.ideal_equilibrium(D(640),D(275000),ZERO)
        with localcontext(h.context()):
            self.assertLess(abs(a['unreacted_fraction']/b['unreacted_fraction']-1),D('1e-24'));self.assertLess(abs(ideal['unreacted_fraction']/delta-1),D('1e-24'));self.assertTrue(all(v['G_minus_candidate_J']>0 for v in a['local_G_diagnostics']))
    def test_atom_balance_and_Euler_identity(self):
        with localcontext(m.context()):
            a=m.at_u(D(640),D(275000),D(2),CARD,KIJ,ZERO);self.assertEqual(a['atoms'],{'H_mol_atoms':D(4),'O_mol_atoms':D(2)});self.assertLess(abs(a['residual_Euler_gap_J_mol']),D('1e-65'))
    def test_trace_depletion_not_zero(self):
        with localcontext(m.context()):
            mu={'h0':[D(0),D(0),D(-180000)],'s0':[D(0)]*3,'mu0':[D(0),D(0),D(-180000)]}
            a=m.equilibrium('640','275000',CARD,KIJ,mu)
            self.assertGreater(a['unreacted_fraction'],0);self.assertLess(a['unreacted_fraction'],D('1e-8'));self.assertLess(a['extent'],1)
    def test_invalid_interactions_and_composition(self):
        bad=deepcopy(KIJ);bad[0][2]='0.04'
        with self.assertRaises(ValueError):m.validate_kij(bad)
        bad=deepcopy(KIJ);bad[1][1]='0.01'
        with self.assertRaises(ValueError):m.validate_kij(bad)
        with localcontext(m.context()):
            for n in ([-1,1,1],[0,0,0]):
                with self.assertRaises(ValueError):m.state('640','275000',n,CARD,KIJ)
            with self.assertRaises(ValueError):m.thermo('640','275000',[0,1,1],CARD,KIJ,ZERO)
    def test_private_equilibrium_context(self):
        expected=m.equilibrium('640','275000',CARD,KIJ,ZERO);old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(study.encoded(m.equilibrium('640','275000',CARD,KIJ,ZERO)),study.encoded(expected));self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)
    def test_strict_sources_and_factorial_counts(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        _,_,p=study.sources();v=study.variants(p)
        self.assertEqual(len(v),7);self.assertEqual(len(study.fixed_cases(p,v)),9*(5+6));self.assertEqual(len(study.equilibrium_cases(p,v)),9*7)
if __name__=='__main__':unittest.main()
