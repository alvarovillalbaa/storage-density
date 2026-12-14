"""T2 authored numerical fixtures; no source records or external calls."""

import sys
import math
from pathlib import Path
import unittest
from decimal import Decimal as D

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import model
import fit
import reference


class MonotoneControls(unittest.TestCase):
    def test_basis_partition(self):
        for q in (-1,0,.2,.25,1.2,1.75,2.5):self.assertAlmostEqual(sum(model.trend_basis(q)),max(q,0))

    def test_basis_knots_continuous(self):
        for q in model.KNOTS:
            a=model.trend_basis(q-1e-10);b=model.trend_basis(q+1e-10)
            self.assertLess(max(abs(x-y) for x,y in zip(a,b)),3e-10)

    def test_nonnegative_slopes_give_monotone_drop(self):
        beta=[1,0,.3,2,0,1,.1,3];values=[sum(a*b for a,b in zip(model.trend_basis(q/20),beta)) for q in range(-10,61)]
        self.assertTrue(all(b>=a for a,b in zip(values,values[1:])))

    def test_current_charge_and_anchor(self):
        X,q=model.features([10,3610],[2,2]);self.assertEqual(q,[0,2]);self.assertEqual(X[0],[0.]*9)
        self.assertEqual(model.predict([10,3610],[2,2],4,[.1]*8+[0])[0],4)

    def test_constant_current_RC_closed_form(self):
        X,_=model.features([0,100],[2,2],100)
        self.assertAlmostEqual(X[-1][-1],2*(1-math.exp(-1)),14)

    def test_independent_features_agree(self):
        r={'t':[0.,1.,30.,500.],'i':[.1,2.,1.,3.],'v':[4.,3.9,3.8,3.7]}
        a,q=model.features(r['t'],r['i'],100);b,qref=reference.features(r,100)
        for x,y in zip(a,b):
            for value,expected in zip(x,y):self.assertAlmostEqual(value,float(expected),12)
        self.assertAlmostEqual(q[-1],float(qref[-1]),14)

    def test_future_voltage_never_enters_predictor(self):
        r={'t':[0,10,20],'i':[0,2,2],'v':[4,3,2]};beta=[.1]*10
        before=model.predict(r['t'],r['i'],r['v'][0],beta,100)
        r['v'][1:]=[100,-100];self.assertEqual(before,model.predict(r['t'],r['i'],r['v'][0],beta,100))

    def test_future_current_does_not_change_past(self):
        a=model.predict([0,10,20],[0,2,2],4,[.1]*10,100);b=model.predict([0,10,20],[0,2,20],4,[.1]*10,100)
        self.assertEqual(a[:2],b[:2]);self.assertNotEqual(a[-1],b[-1])

    def test_nonnegative_fit_active_boundary(self):
        out=fit.nnls([[1.,0.],[0.,1.],[1.,1.]],[2.,-1.,1.],[1.,1.,1.])
        self.assertEqual(list(map(float,out['chosen']['coefficients'])),[1.5,0.])

    def test_negative_target_has_zero_solution(self):
        out=fit.nnls([[1.],[2.]],[-1.,-2.],[1.,1.]);self.assertEqual(out['chosen']['coefficients'],['0'])

    def test_unobserved_column_is_explicit(self):
        out=fit.nnls([[1.,0.],[2.,0.]],[1.,2.],[1.,1.]);self.assertEqual(out['unobserved_columns_fixed_zero'],[1])
        self.assertAlmostEqual(float(out['chosen']['coefficients'][0]),1.,14);self.assertEqual(out['chosen']['coefficients'][1],'0')

    def test_authored_parameter_recovery_and_independent_fit(self):
        t=[float(j*120) for j in range(41)];i=[0.]+[2.+.5*math.sin(j*1.7) for j in range(1,41)]
        beta=[.05+.01*j for j in range(8)]+[.02,.03];v=model.predict(t,i,4.2,beta,100)
        record={'t':t,'i':i,'v':v};primary=fit.solve([record],100);independent=reference.solve([record],100)
        for actual,other,expected in zip(primary['chosen']['coefficients'],independent['coefficients'],beta):
            self.assertAlmostEqual(float(actual),expected,8);self.assertAlmostEqual(float(actual),float(other),8)

    def test_weighted_replication_invariance(self):
        a=fit.nnls([[1.],[2.]],[1.,3.],[.5,.5]);b=fit.nnls([[1.],[1.],[2.]],[1.,1.,3.],[.25,.25,.5])
        self.assertAlmostEqual(float(a['chosen']['coefficients'][0]),float(b['chosen']['coefficients'][0]),14)

    def test_singular_faces_retained_as_refusals(self):
        out=fit.nnls([[1.,1.],[2.,2.]],[1.,2.],[1.,1.]);self.assertGreater(out['face_counts']['rank_refused'],0)
        self.assertAlmostEqual(float(out['chosen']['macro_training_MSE_V2']),0,14)

    def test_prediction_domain_guards(self):
        for t,i,beta,tau in (([0,0],[1,1],[0]*9,None),([0,1],[1],[0]*9,None),([0,1],[1,1],[-1]*9,None),([0,1],[1,1],[0]*10,0)):
            with self.assertRaises(ValueError):model.predict(t,i,4,beta,tau)
        with self.assertRaises(ValueError):model.trend_basis(float('nan'))


if __name__=='__main__':unittest.main()
