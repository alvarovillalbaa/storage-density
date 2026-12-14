"""T2 authored circuit fixtures; no empirical samples or filesystem writes."""

import importlib.util
import math
from decimal import Decimal as D, localcontext
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("continuous_energy", HERE / "energy.py")
energy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(energy)
spec2 = importlib.util.spec_from_file_location("closed_energy", HERE / "reference.py")
reference = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(reference)


class EnergyControls(unittest.TestCase):
    def kernel(self, **overrides):
        args = dict(q=0., z=0., i0=2., i1=2., h=10., v0=4., initial_i=2.,
                    a1=0., a2=0., r0=.1, rp=.2, tau=5.)
        args.update(overrides)
        return energy.interval(**args)

    def test_constant_rint(self):
        r = self.kernel(rp=0., tau=None)
        self.assertAlmostEqual(r['terminal_Wh'], 4*2*10/3600, places=14)
        self.assertAlmostEqual(r['ohmic_Wh'], .1*4*10/3600, places=14)
        self.assertEqual(r['rc_resistor_Wh'], 0.)
        self.assertEqual(r['storage_change_Wh'], 0.)

    def test_constant_rc_closed_solution(self):
        r = self.kernel()
        expected_z = 2*(1-math.exp(-2))
        port = .2*4*(10-5*(1-math.exp(-2)))/3600
        loss = .2*4*(10-10*(1-math.exp(-2))+2.5*(1-math.exp(-4)))/3600
        self.assertAlmostEqual(r['z'], expected_z, places=14)
        self.assertAlmostEqual(r['rc_port_Wh'], port, places=14)
        self.assertAlmostEqual(r['rc_resistor_Wh'], loss, places=14)
        self.assertAlmostEqual(r['rc_port_Wh'], r['rc_resistor_Wh']+r['storage_change_Wh'], places=14)

    def test_zero_current_relaxes_initial_storage(self):
        r = self.kernel(z=2., i0=0., i1=0.)
        self.assertEqual(r['terminal_Wh'], 0.)
        self.assertEqual(r['rc_port_Wh'], 0.)
        self.assertGreater(r['rc_resistor_Wh'], 0.)
        self.assertLess(r['storage_change_Wh'], 0.)
        self.assertAlmostEqual(r['rc_resistor_Wh'], -r['storage_change_Wh'], places=14)

    def test_charge_current_returns_branch_energy(self):
        r = self.kernel(z=2., i0=-2., i1=-2., h=.1)
        self.assertLess(r['rc_port_Wh'], 0.)
        self.assertGreater(r['rc_resistor_Wh'], 0.)
        self.assertLess(r['storage_change_Wh'], 0.)
        self.assertAlmostEqual(r['balance_Wh'], 0., places=14)

    def test_quadratic_source_primitive(self):
        r = self.kernel(a1=-.3, a2=-.2, q=.7, i0=-1., i1=3.)
        self.assertAlmostEqual(r['source_Wh'], r['source_primitive_Wh'], places=14)
        self.assertAlmostEqual(r['balance_Wh'], 0., places=14)

    def test_subdivision_preserves_ramp(self):
        args = dict(q=.2,z=.3,i0=-1.,i1=3.,h=10.,v0=4.,initial_i=2.,a1=-.4,a2=.1,r0=.2,rp=.3,tau=5.)
        full = energy.interval(**args)
        left = energy.interval(**dict(args,i1=1.,h=5.))
        right = energy.interval(**dict(args,q=left['q'],z=left['z'],i0=1.,h=5.))
        for key in ('source_Wh','terminal_Wh','ohmic_Wh','rc_resistor_Wh','rc_port_Wh','storage_change_Wh'):
            self.assertAlmostEqual(full[key],left[key]+right[key],places=13)
        self.assertAlmostEqual(full['z'],right['z'],places=14)

    def test_very_short_interval(self):
        r = self.kernel(h=1e-10)
        self.assertGreater(r['z'],0.)
        self.assertGreaterEqual(r['rc_resistor_Wh'],0.)
        self.assertLess(abs(r['balance_Wh']),1e-20)

    def test_steady_branch_has_no_storage_change(self):
        r = self.kernel(z=2.)
        self.assertEqual(r['z'],2.)
        self.assertEqual(r['storage_change_Wh'],0.)
        self.assertAlmostEqual(r['rc_port_Wh'],r['rc_resistor_Wh'],places=14)

    def test_nodal_interpolation_can_change_energy(self):
        r = self.kernel()
        v0 = 4.
        v1 = 4.-.2*r['z']
        linear = (v0+v1)*2*10/7200
        self.assertGreater(abs(r['terminal_Wh']-linear),1e-5)

    def test_polynomial_operations_known_integral(self):
        self.assertEqual(energy.product([1.,2.],[3.,4.]),[3.,10.,8.])
        self.assertEqual(energy.integral([0.,2.]),1.)

    def test_negative_resistances_and_invalid_times_refused(self):
        for overrides in ({'r0':-.1},{'rp':-.1},{'h':0.},{'tau':0.},{'tau':None},{'h':float('nan')}):
            with self.assertRaises(ValueError):
                self.kernel(**overrides)

    def test_resource_budget_refuses_unbounded_subdivision(self):
        with self.assertRaises(ValueError):
            self.kernel(h=1e9)

    def test_independent_constant_rc(self):
        with localcontext() as ctx:
            ctx.prec=70
            r=reference.step(D(0),D(0),D(2),D(2),D(10),D(4),D(2),D(0),D(0),D('.1'),D('.2'),D(5))
            expected=2*(1-D(-2).exp())
            self.assertLess(abs(r['z']-expected),D('1e-65'))
            self.assertLess(abs(r['balance_Wh']),D('1e-65'))

    def test_independent_matches_ramp_and_nonzero_initial_state(self):
        with localcontext() as ctx:
            ctx.prec=70
            values=(.7,.3,-1.,3.,7.,4.,2.,-.3,.2,.1,.2,5.)
            expected=reference.step(*map(D.from_float,values))
            actual=energy.interval(**dict(zip(('q','z','i0','i1','h','v0','initial_i','a1','a2','r0','rp','tau'),values)))
            for key in energy.TRANSFERS:
                self.assertLess(abs(D.from_float(actual[key])-expected[key]),D('1e-14'))

    def test_independent_zero_current_storage(self):
        with localcontext() as ctx:
            ctx.prec=70
            r=reference.step(D(0),D(2),D(0),D(0),D(10),D(4),D(0),D(0),D(0),D('.1'),D('.2'),D(5))
            self.assertLess(abs(r['terminal_Wh']),D('1e-65'))
            self.assertLess(abs(r['rc_resistor_Wh']+r['storage_change_Wh']),D('1e-65'))


if __name__ == '__main__':
    unittest.main()
