"""T2 authored pseudo-fluid and chemical fixtures; no registered states."""
from copy import deepcopy
from decimal import Decimal as D, getcontext
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import eos
import independent
import study

CARD = {'Tc_K':'100','pc_Pa':'5000000','acentric':'0.12'}


class TestAuthoredEOS(unittest.TestCase):
    def test_pressure_integral_matches_departures(self):
        a = eos.state('650','275000',CARD)
        b = independent.integrate('650','275000',CARD)
        for k,v in b.items():
            self.assertLess(abs(D(a[k])-v),D('1e-24')*max(1,abs(v)),k)

    def test_dilution_limit(self):
        a = eos.state('650','0.000001',CARD)
        self.assertLess(abs(D(a['Z'])-1),D('1e-12'))
        self.assertLess(abs(D(a['g_res_J_mol'])),D('1e-8'))

    def test_reject_inputs(self):
        for T,p in [('449','10'),('1101','10'),('650','0'),('650','1200001'),('NaN','10'),('1e3','10'),(650,'10'),('650',True)]:
            with self.subTest(T=T,p=p),self.assertRaises(ValueError):
                eos.state(T,p,CARD)

    def test_parameters_invalid(self):
        for key,value in [('Tc_K','0'),('pc_Pa','-1'),('acentric','2')]:
            with self.assertRaises(ValueError):
                eos.state('650','275000',{**CARD,key:value})

    def test_context_isolation(self):
        expected = eos.state('650','275000',CARD)
        old = getcontext().copy()
        try:
            getcontext().prec = 8
            self.assertEqual(expected,eos.state('650','275000',CARD))
            self.assertEqual(getcontext().prec,8)
            a = independent.integrate('650','275000',CARD)
            self.assertLess(abs(a['Z']-D(expected['Z'])),D('1e-24'))
        finally:
            from decimal import setcontext
            setcontext(old)

    def test_gaussian_polynomial_moments(self):
        from decimal import localcontext, Context
        with localcontext(Context(prec=95)):
            for n in (16,32):
                for k in (0,1,5,2*n-1):
                    got = sum(w*x**k for x,w in independent.gauss(n))
                    self.assertLess(abs(got-D(1)/(k+1)),D('1e-85'))

    def test_authored_chemical_ledger(self):
        old = {'case_id':'authored640','conditions':{'temperature_K':'640','species_pressures_Pa':dict.fromkeys(eos.SPECIES,'150000')},
               'constants':{'R_J_mol_K':str(eos.R),'F_C_mol':str(eos.F)},'reaction':{'reversible_electrical_work_J_mol':'0'},
               'species_ledger':[{'species_id':s,'stoichiometric_coefficient':nu,'h_J_mol':'0','s_actual_J_mol_K':'0','chemical_potential_J_mol':'0'}
                                 for s,nu in zip(eos.SPECIES,('-1','-0.5','1'))]}
        card = {'species':dict.fromkeys(eos.SPECIES,CARD)}
        row = eos.reaction(old,card)
        r = row['reaction']
        from decimal import localcontext
        with localcontext(eos.context()):
            self.assertLess(abs(-D(r['delta_h_J'])-D(r['reversible_work_J'])-D(r['heat_rejected_J'])),D('1e-50'))
        wrong = deepcopy(old);wrong['constants']['R_J_mol_K']='8.314'
        with self.assertRaises(ValueError):
            eos.reaction(wrong,card)
        wrong = deepcopy(old);wrong['species_ledger'][0]['stoichiometric_coefficient']='1'
        with self.assertRaises(ValueError):
            eos.reaction(wrong,card)

    def test_strict_json(self):
        for raw in ('{"a":1,"a":2}','{"a":NaN}'):
            with self.assertRaises(ValueError):
                study.load(raw)

    def test_three_roots_and_metastable_refusal(self):
        from decimal import localcontext
        card = {'Tc_K':'600','pc_Pa':'4000000','acentric':'0.1'}
        state = eos.state('480','100000',card)
        self.assertEqual(len(state['roots']),3)
        independent_state = independent.integrate('480','100000',card)
        with localcontext(eos.context()):
            self.assertLess(abs(D(state['ln_phi'])-independent_state['ln_phi']),D('1e-24'))
        with self.assertRaises(ValueError):
            eos.state('450','1200000',card)


if __name__ == '__main__':
    unittest.main()
