"""Distinct circuit solutions,passive regression and evaluation access controls."""
from copy import deepcopy
from decimal import Decimal as D,localcontext
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import model,fit,reference,data

def artificial():
    t=[0.,1.,3.,6.,10.,15.,21.,28.,36.,45.,55.,66.];i=[0.,2.,1.,3.,0.,4.,1.,0.,3.,1.,2.,0.];q=0.;v=[4.]
    for j in range(1,len(t)):
        q+=(t[j]-t[j-1])*(i[j-1]+i[j])/7200;v.append(4.-.2*q-.3*q*q-.05*i[j])
    return {'cell_id':'artificial','operation_index':1,'discharge_index':1,'t':t,'i':i,'v':v}

class TestVoltage(unittest.TestCase):
    def test_01_RC_constant_current(self):self.assertAlmostEqual(model.propagate(0,2,2,5,10),2*(1-math.exp(-.5)),places=14)
    def test_02_RC_equilibrium(self):self.assertEqual(model.propagate(2,2,2,5,10),2)
    def test_03_RC_zero_current_decay(self):self.assertAlmostEqual(model.propagate(2,0,0,5,10),2*math.exp(-.5),places=14)
    def test_04_linear_current_solution(self):self.assertAlmostEqual(model.propagate(0,0,1,1,2),1-2*(1-math.exp(-.5)),places=14)
    def test_05_RC_semigroup(self):
        a=model.propagate(0,0,1,1,2);b=model.propagate(a,1,2,1,2);self.assertAlmostEqual(b,model.propagate(0,0,2,2,2),places=14)
    def test_06_positive_time_guard(self):
        with self.assertRaises(ValueError):model.propagate(0,0,1,0,2)
    def test_07_positive_tau_guard(self):
        with self.assertRaises(ValueError):model.propagate(0,0,1,1,0)
    def test_08_charge_in_Ah(self):
        r={'t':[0.,3600.],'i':[2.,2.]};self.assertEqual(model.features(r)[1][0],2.)
    def test_09_initial_increment_zero(self):self.assertEqual(model.features(artificial(),5)[0],[0.,0.,-0.,-0.])
    def test_10_signed_current(self):self.assertEqual(model.features({'t':[0.,3600.],'i':[-2.,-2.]})[1][0],-2.)
    def test_11_time_guard(self):
        with self.assertRaises(ValueError):model.features({'t':[0.,0.],'i':[0.,1.]})
    def test_12_initial_voltage_anchor(self):self.assertEqual(model.predict(artificial(),[-.2,-.3,.05])[0],4.)
    def test_13_future_voltage_not_a_feature(self):
        r=artificial();a=model.predict(r,[-.2,-.3,.05]);r['v'][1:]=[99.]*11;self.assertEqual(a,model.predict(r,[-.2,-.3,.05]))
    def test_14_temperature_not_a_feature(self):
        r=artificial();a=model.predict(r,[-.2,-.3,.05]);r['temperature']=[999.]*12;self.assertEqual(a,model.predict(r,[-.2,-.3,.05]))
    def test_15_capacity_not_a_feature(self):
        r=artificial();a=model.predict(r,[-.2,-.3,.05]);r['Capacity']=0.;self.assertEqual(a,model.predict(r,[-.2,-.3,.05]))
    def test_16_known_passive_regression(self):
        out=fit.solve([artificial()])['chosen']['coefficients'];self.assertTrue(all(abs(float(a)-b)<1e-10 for a,b in zip(out,[-.2,-.3,.05])))
    def test_17_negative_resistance_rejected_by_projection(self):
        r=artificial();r['v']=[v+.1*i for v,i in zip(r['v'],r['i'])];self.assertEqual(float(fit.solve([r])['chosen']['coefficients'][2]),0.)
    def test_18_record_duplication_preserves_fit(self):
        a=fit.solve([artificial()])['chosen']['coefficients'];b=fit.solve([artificial(),artificial()])['chosen']['coefficients'];self.assertTrue(all(abs(float(x)-float(y))<1e-10 for x,y in zip(a,b)))
    def test_19_reference_gaussian_solve(self):
        with localcontext() as c:c.prec=80;self.assertEqual(reference.linear([[D(2),D(1)],[D(1),D(3)]],[D(5),D(5)]),[D(2),D(1)])
    def test_20_reference_fit(self):
        out=reference.solve([artificial()]);self.assertTrue(all(abs(D(a)-D(str(b)))<D('1e-10') for a,b in zip(out['coefficients'],[-.2,-.3,.05])))
    def test_21_reference_dynamic_features(self):
        r=artificial();a=model.features(r,5);b=reference.features(r,'5');self.assertLess(max(abs(x-float(y)) for u,v in zip(a,b) for x,y in zip(u,v)),1e-12)
    def test_22_energy_constant(self):self.assertEqual(model.energy([0,3600],[3,3],[2,2]),6.)
    def test_23_energy_linear_product(self):self.assertAlmostEqual(model.energy([0,3600],[1,2],[1,2]),7/3,places=14)
    def test_24_reference_energy(self):self.assertLess(abs(reference.energy([0,3600],[1,2],[1,2])-D(7)/3),D('1e-25'))
    def test_25_score_excludes_initial_anchor(self):self.assertEqual(model.score([artificial()],[-.2,-.3,.05])['rows'][0]['scored_samples'],11)
    def test_26_reference_score_zero_residual(self):self.assertLess(reference.score([artificial()],['-.2','-.3','.05'])['macro_RMSE_V'],D('1e-14'))
    def test_27_heldout_guard_before_io(self):
        log=[]
        with self.assertRaises(ValueError):data.load_cell('B0027',['B0025','B0026'],log)
        self.assertEqual(log,[])
    def test_28_source_cell_guard(self):
        with self.assertRaises(ValueError):data.load_cell('unknown',['B0025'],[])
    def test_29_partition_leakage_refused(self):
        import study
        with self.assertRaises(ValueError):study.validate_partitions({'training_cells':['B0025'],'selection_cells':['B0026'],'evaluation_cells':['B0025','B0028'],'tau_grid_s':['1']})
    def test_30_duplicate_time_constant_refused(self):
        import study
        with self.assertRaises(ValueError):study.validate_partitions({'training_cells':['B0025'],'selection_cells':['B0026'],'evaluation_cells':['B0027','B0028'],'tau_grid_s':['1','1']})

if __name__=='__main__':unittest.main()
