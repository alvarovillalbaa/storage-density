"""T2 authored information boundaries, anchors, projections and controls."""

import importlib.util
import math
from decimal import Decimal as D, localcontext
from pathlib import Path
import unittest


HERE=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('prefix_conditioning',HERE/'conditioning.py')
model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
spec2=importlib.util.spec_from_file_location('initial_reference',HERE/'reference.py')
reference=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(reference)


def fixture():
    times=[0.,10.,20.,30.,100.,300.,400.,500.]
    path={'elapsed':times,'gains':[model.gain(t) for t in times],
          'zero':[4.-t/10000 for t in times],'rint':[4.-t/10000 for t in times]}
    target=[b+.2*g for b,g in zip(path['zero'],path['gains'])]
    return path,target


class ConditioningControls(unittest.TestCase):
    def test_anchor_and_known_gain(self):
        self.assertEqual(model.gain(0),0.)
        self.assertAlmostEqual(model.gain(100),1-math.exp(-1),places=15)
        self.assertGreater(model.gain(1e-12),0.)

    def test_exact_authored_scalar_and_normal_equation(self):
        r=model.project([.1,.2,.3],[.02,.04,.06])
        self.assertAlmostEqual(r['p0_V'],.2,places=15)
        self.assertAlmostEqual(r['normal_equation_residual'],0.,places=15)

    def test_prefix_recovers_authored_state(self):
        path,target=fixture();r=model.evaluate(path,target,30)
        self.assertAlmostEqual(r['prefix']['p0_V'],.2,places=14)
        self.assertLess(r['scores']['oneRC_prefix_state']['MSE_V2'],1e-28)
        self.assertGreater(r['scores']['oneRC_zero']['MSE_V2'],.01)

    def test_suffix_voltage_mutation_does_not_change_prefix_forecast(self):
        path,target=fixture();before=model.prefix(path,target,30)
        changed=[v if t<=30 else v+10 for t,v in zip(path['elapsed'],target)]
        after=model.prefix(path,changed,30)
        self.assertEqual(before,after)
        a=[b+before['p0_V']*g for b,g in zip(path['zero'],path['gains'])]
        b=[v+after['p0_V']*g for v,g in zip(path['zero'],path['gains'])]
        self.assertEqual(a,b)
        self.assertNotEqual(model.evaluate(path,target,30)['suffix_oracle_p0_V'],model.evaluate(path,changed,30)['suffix_oracle_p0_V'])

    def test_common_scored_suffix_for_all_cutoffs(self):
        path,target=fixture()
        rows=[model.evaluate(path,target,t) for t in (30,100,300)]
        self.assertTrue(all(r['scored_samples']==2 and r['score_index_start']==6 for r in rows))
        self.assertTrue(all(r['first_scored_elapsed_s']>300 for r in rows))

    def test_future_or_anchor_prefix_triple_refused(self):
        for time in (0.,31.,float('nan')):
            with self.assertRaises(ValueError):
                model.fit_prefix([{'elapsed_s':10.,'gain':.1,'residual_V':.1},
                                  {'elapsed_s':time,'gain':.2,'residual_V':.1}],30)

    def test_insufficient_duplicate_unordered_prefix_refused(self):
        row={'elapsed_s':10.,'gain':.1,'residual_V':.1}
        for rows in ([row],[row,row],[dict(row,elapsed_s=20),row]):
            with self.assertRaises(ValueError):model.fit_prefix(rows,30)

    def test_gain_and_projection_domains_refused(self):
        for args in ((-1,100),(1,0),(float('inf'),100)):
            with self.assertRaises(ValueError):model.gain(*args)
        for gains,residuals in (([],[]),([0.],[1.]),([1.1],[1.]),([.1],[float('nan')]),([.1,.2],[1.])):
            with self.assertRaises(ValueError):model.project(gains,residuals)

    def test_signed_scalar_is_not_clipped(self):
        r=model.project([.1,.2],[-.3,-.6])
        self.assertAlmostEqual(r['p0_V'],-3.,places=14)

    def test_deterministic_noise_amplification_is_attained(self):
        gains=[.1,.2,.3];residuals=[.02,.04,.06];epsilon=.001
        before=model.project(gains,residuals);after=model.project(gains,[r+epsilon for r in residuals])
        self.assertAlmostEqual(after['p0_V']-before['p0_V'],epsilon*before['Linf_to_p0_gain'],places=14)
        self.assertAlmostEqual(after['bias_V']-before['bias_V'],epsilon,places=14)

    def test_oracle_dominates_zero_and_any_prefix_scalar(self):
        path,target=fixture();target=[v+(.03 if j%2 else -.02) for j,v in enumerate(target)]
        r=model.evaluate(path,target,30)
        self.assertTrue(r['oracle_MSE_inequalities_pass'])
        self.assertLessEqual(r['scores']['oneRC_suffix_oracle']['MSE_V2'],r['scores']['oneRC_prefix_state']['MSE_V2']+1e-15)

    def test_bias_control_absorbs_constant_prefix_error(self):
        path,target=fixture();target=[b+.1 for b in path['zero']];target[0]=path['zero'][0]
        r=model.evaluate(path,target,30)
        self.assertLess(r['scores']['oneRC_prefix_bias']['MSE_V2'],1e-28)
        self.assertGreater(r['scores']['oneRC_prefix_state']['MSE_V2'],.01)

    def test_absent_common_suffix_refused(self):
        path,target=fixture()
        with self.assertRaises(ValueError):model.evaluate(path,target,30,score_after=500)

    def test_model_path_receives_initial_voltage_only(self):
        class Fixed:
            def predict(self,record,coefficients,tau):
                if len(record['v'])!=1:raise AssertionError('future voltage supplied')
                return [record['v'][0] for _ in record['t']]
        source={'t':[10.,20.,40.],'i':[0.,1.,1.],'v':[4.,3.,2.]}
        models={'rint':([0,0,0],None),'oneRC':([0,0,0,0],100.)}
        result=model.paths(source,Fixed(),models)
        self.assertEqual(result['elapsed'],[0.,10.,30.])
        self.assertEqual(result['zero'],[4.,4.,4.])

    def test_independent_exact_projection(self):
        with localcontext() as ctx:
            ctx.prec=70
            result=reference.projection([D('.1'),D('.2')],[D('.02'),D('.04')])
            self.assertEqual(result['p0_V'],D('.2'))
            self.assertEqual(result['normal_equation_residual'],0)

    def test_independent_authored_suffix_metrics(self):
        path,target=fixture();primary=model.evaluate(path,target,30)
        with localcontext() as ctx:
            ctx.prec=70
            p={k:[D.from_float(v) for v in values] for k,values in path.items()}
            result=reference.evaluate(p,target,D(30))
            for arm in model.ARMS:
                self.assertLess(abs(D(primary['scores'][arm]['MSE_V2'])-result['scores'][arm]['MSE_V2']),D('1e-14'))

    def test_independent_forced_state_with_time_translation(self):
        models={'rint':(['0','0','0'],None),'oneRC':(['0','0','0','.2'],100.)}
        record={'t':[17.,117.,217.],'i':[2.,2.,2.],'v':[4.,0.,0.]}
        with localcontext() as ctx:
            ctx.prec=70
            path=reference.paths(record,models)
            self.assertEqual(path['elapsed'],[D(0),D(100),D(200)])
            self.assertLess(abs(path['zero'][1]-(D(4)-D.from_float(.2)*2*(1-D(-1).exp()))),D('1e-60'))


if __name__=='__main__':unittest.main()
