"""T1 rational/convex inequalities;T2 exact polynomial two-phase oracles."""
from fractions import Fraction as F
from copy import deepcopy
import unittest
from upstream import I
import localize as l
import reference as r


def protocol(budget=8191):return dict(domain=['0','1','-1','1'],relative_composition_radius='.001',w_radius='.001',parent_margin_fraction='.5',exterior_threshold='1e-12',minimum_phase_mole_weight='.1',maximum_cells=budget,maximum_depth=40)


def exact_minimum(box,single=False):
    x0,x1,w0,w1=map(F,box);points=[x0,x1]
    for q in ([F(1,2)] if single else [F(3,10),F(1,2),F(7,10)]):
        if x0<=q<=x1:points.append(q)
    def f(x):return (x-F(1,2))**2 if single else ((x-F(3,10))*(x-F(7,10)))**2
    return min(map(f,points))+(F(0) if w0<=0<=w1 else min(w0*w0,w1*w1))


def oracle(single=False):
    def state(X,W,p,mu,alternate=False):
        d=X-I('.5')
        if single:value=d.square()+W.square();gx=2*d;hxx=I(2)
        else:value=(d.square()-I('.04')).square()+W.square();gx=4*d*(d.square()-I('.04'));hxx=12*d.square()-I('.16')
        # A valid deliberately loose natural range exercises anchored exclusions.
        if X.lo<X.hi or W.lo<W.hi:value=I(min(value.lo,-1),max(value.hi,1))
        return dict(v=value,g=[[gx.lo,gx.hi],[(2*W).lo,(2*W).hi]],d=[hxx.lo,I(2).lo],h=[[hxx,I(0)],[I(0),I(2)]])
    return state


def fixture(single=False,budget=8191):
    proto=protocol(budget);leaves=[]
    for i in range(8):
        path=''.join('b' if v=='1' else 'a' for v in format(i,'03b'));box=l.v2.box_from_path(path,proto['domain']);bound=str(exact_minimum(box,single))
        leaves.append(dict(path=path,lower=bound,alternate_lower=bound,method='convex',alternate_method='convex',faces='',alternate_faces=''))
    parent=dict(plane_exact=['0','0'],guides=[['.3','0'],['.7','0']],endpoint_gaps=[dict(plane_gap_G_over_RT=['0','0'])]*2,certificate=dict(domain=proto['domain'],leaves=leaves))
    if single:parent['endpoint_gaps']=[dict(plane_gap_G_over_RT=['.04','.04'])]*2
    compact=dict(proved=True,tail_lower_exact='1',uniform_trial_upper='.3',uniform_trial_w_interval=['0','0'])
    def fallback(box,p,mu,guides,alt):return dict(lower=str(exact_minimum(box,single)),method='T2_exact_polynomial',faces='',scores=['1','0'])
    return parent,proto,compact,oracle(single),fallback


def run_fixture(single=False,budget=8191):
    parent,p,c,o,f=fixture(single,budget);return l.certificate(None,parent,p,oracle=o,fallback=f,compact_proof=c)


class LocalizationTests(unittest.TestCase):
    def test_quadratic_interior_vertex(self):self.assertEqual(l.quadratic_minimum(2,[2,2],-2,2),-1)
    def test_quadratic_positive_constrained_minimum(self):self.assertEqual(l.quadratic_minimum(2,[0,0],1,2),1)
    def test_interval_gradient_sign(self):
        self.assertEqual(l.quadratic_minimum(2,[-1,2],-3,4),-1);self.assertEqual(l.quadratic_minimum(2,[-1,2],1,2),0)
    def test_invalid_quadratic_refused(self):
        with self.assertRaises(ValueError):l.quadratic_minimum(0,[0,0],0,1)
    def test_indefinite_curvature_refused(self):
        s=dict(d=[I(1).lo,I(1).lo],h=[[I(1),I(2)],[I(2),I(1)]]);self.assertIsNone(l.coercivity(s))
    def test_anchor_outside_target_box(self):
        p=[F(0),F(0)];center=dict(v=I(0),g=[[I(0).lo,I(0).hi],[I(0).lo,I(0).hi]]);whole=dict(d=[I(2).lo,I(2).lo],h=[[I(2),I(0)],[I(0),I(2)]])
        out=l.anchored_bound([F(1),F(2),F(0),F(0)],p,center,whole);self.assertEqual(F(out['lower']),1)
    def test_nonzero_anchor_gradient_not_ignored(self):
        center=dict(v=I(1),g=[[I(2).lo,I(2).hi],[I(0).lo,I(0).hi]]);whole=dict(d=[I(2).lo,I(2).lo],h=[[I(2),I(0)],[I(0),I(2)]])
        out=l.anchored_bound([F(-2),F(2),F(0),F(0)],[F(0),F(0)],center,whole);self.assertEqual(F(out['lower']),0)
    def test_core_relative_widths(self):
        parent,p,*_=fixture();cores=l.geometry(parent,p)
        for core in cores:self.assertLessEqual(F(core['relative_x_radius_exact']),F('.001'))
    def test_core_roots_cover_parent_area(self):
        parent,p,*_=fixture();seed=l.roots(parent,l.geometry(parent,p),p['domain']);self.assertEqual(len(seed),24);self.assertEqual(sum((b[1]-b[0])*(b[3]-b[2]) for b in seed.values()),2)
    def test_positive_two_phase_certificate(self):
        out=run_fixture();self.assertEqual(out['status'],'CERTIFIED_MODEL_PHASE_PAIR');self.assertFalse(out['unresolved']);self.assertTrue(out['theorem']['model_phase_pair_unique']);self.assertTrue(any(v['primary_route'].startswith('anchor') for v in out['leaves']))
        self.assertEqual(out['inherited_exclusions'],6);self.assertEqual(out['considered_cells'],24)
        t=out['theorem'];self.assertLessEqual(F(t['liquid_O2_interval_exact'][0]),F('.3'));self.assertGreaterEqual(F(t['liquid_O2_interval_exact'][1]),F('.3'));self.assertLessEqual(F(t['vapor_O2_interval_exact'][0]),F('.7'));self.assertGreaterEqual(F(t['vapor_O2_interval_exact'][1]),F('.7'))
    def test_proxy_and_lever_enclosures(self):
        t=run_fixture()['theorem'];lo,hi=map(F,t['inverse_liquid_composition_proxy_ratio_exact']);self.assertLessEqual(lo,1);self.assertGreaterEqual(hi,1);self.assertGreaterEqual(lo,1/F('1.001'));self.assertLessEqual(hi,1/F('.999'));a,b=map(F,t['vapor_mole_weight_interval_exact']);self.assertTrue(a<=F('.5')<=b)
    def test_zero_budget_not_promoted(self):
        out=run_fixture(budget=0);self.assertEqual(out['status'],'INDETERMINATE_PARTITION');self.assertIsNone(out['theorem']);self.assertEqual(len(out['unresolved']),24)
    def test_single_phase_oracle_not_forced_to_two(self):
        out=run_fixture(single=True,budget=511);self.assertNotEqual(out['status'],'CERTIFIED_MODEL_PHASE_PAIR');self.assertTrue(out['unresolved'])
    def test_missing_curvature_proofs_not_promoted(self):
        out=run_fixture();t=l.derive(out['cores'],0,0,'1e-12','.1',out['compactness'],[]);self.assertIn('strict_core_convexity',t['errors']);self.assertFalse(t['model_phase_pair_enclosed'])
    def test_unproved_compactness_not_promoted(self):
        out=run_fixture();compact=deepcopy(out['compactness']);compact['proved']=False;t=l.derive(out['cores'],0,0,'1e-12','.1',compact,out['core_proofs']);self.assertIn('compact_model_minimum',t['errors'])
    def test_exterior_gap_too_weak_not_promoted(self):
        out=run_fixture();t=l.derive(out['cores'],-F('1e-6'),0,'1e-12','.1',out['compactness'],out['core_proofs']);self.assertFalse(t['model_phase_pair_enclosed'])
    def test_independent_quadratic_formulation(self):
        for m in [F(1),F(2),F(3,2)]:
            for g in [[-2,-1],[-1,2],[0,0]]:
                for a,b in [[-3,4],[-2,-1],[1,2]]:self.assertEqual(l.quadratic_minimum(m,g,a,b),r.rational_quadratic(m,g,a,b))
    def check_fixture(self,out):
        parent,p,c,o,f=fixture();return r.check(out,None,parent,p,oracle=o,fallback=f,compact_proof=c)
    def test_reference_accepts_complete_toy_proof(self):
        out=self.check_fixture(run_fixture());self.assertFalse(out['errors']);self.assertTrue(out['model_phase_pair_verified'])
    def test_reference_rejects_inherited_tampering(self):
        out=run_fixture();next(v for v in out['leaves'] if v['kind']=='inherited')['primary_lower']='100';check=self.check_fixture(out);self.assertIn('cell_lower_readback',check['errors']);self.assertFalse(check['model_phase_pair_verified'])
    def test_reference_rejects_missing_root(self):
        out=run_fixture();out['leaves'].pop();check=self.check_fixture(out);self.assertTrue(check['errors']);self.assertFalse(check['model_phase_pair_verified'])
    def test_reference_rejects_physical_Henry_promotion(self):
        out=run_fixture();out['theorem']['physical_Henry_error_bounded']=True;check=self.check_fixture(out);self.assertIn('independent_exact_phase_theorem',check['errors']);self.assertFalse(check['model_phase_pair_verified'])
    def test_reference_checks_single_phase_counterexample(self):
        parent,p,c,o,f=fixture(single=True);out=l.certificate(None,parent,p,oracle=o,fallback=f,compact_proof=c);check=r.check(out,None,parent,p,oracle=o,fallback=f,compact_proof=c);self.assertFalse(check['errors']);self.assertFalse(check['model_phase_pair_verified'])


if __name__=='__main__':unittest.main()
