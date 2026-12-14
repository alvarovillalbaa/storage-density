"""T1 exact rational bounds;T2 invented ideal and nonideal PR fixtures."""
from decimal import localcontext
from fractions import Fraction as F
import unittest
import bounds as b
import reference as r
from parent import I,D,NEAR,old


def overlap(a,c):return max(a.lo,c.lo)<=min(a.hi,c.hi)


def ideal():
    p=dict(P=I(1),R=I(1),T=I(1),ao=I(0),aw=I(0),across=I(0),bo=I(1),bw=I(1),sqrt2=I(2).sqrt())
    with localcontext(NEAR):mu=str((1-D(2).ln()).quantize(D('1e-40')))
    return p,[mu,mu]


def nonideal():
    p,mu=ideal();p.update(ao=I('.1'),aw=I('.8'),across=I('.2'),bo=I('1.1'));return p,mu


def protocol(budget=511):return dict(domain=['0','1','-8','8'],epsilon_G_over_RT='0.0001',maximum_boxes=budget,maximum_depth=40)


def toy_record():
    p,_=ideal();source=dict(observation_id='T2-ideal',kij='0',solution=dict(liquid_O2_fraction='.5',vapor_O2_fraction='.5',liquid=dict(ln_phi=['0','1','1'],v_m3_mol='2'),vapor=dict(ln_phi=['0','1','1'],v_m3_mol='2')))
    mu,guides,endpoints=b.planes_and_guides(source,p);cert=b.certificate(p,mu,guides,protocol());upper=max(F(v['plane_gap_G_over_RT'][1]) for v in endpoints)
    record=dict(observation_id=source['observation_id'],kij='0',plane_exact=mu,guides=guides,endpoint_gaps=endpoints,certificate=cert,candidate_global_gap_upper_G_over_RT=str((I(F('0.0001'))+I(upper)).hi),empirical_validation=False,exact_coexistence_certified=False)
    return record,p,source


class BoundsTests(unittest.TestCase):
    def test_quadratic_exact_extrema(self):
        q=b.quadratic(I(1),I(-4),I(4),I(0,1));self.assertEqual(q.lo,0);self.assertEqual(q.hi,1)
    def test_quadratic_coefficient_enclosure(self):
        q=b.quadratic(I('-1','2'),I('-3','4'),I('-2','3'),I('.1','.9'))
        for c0 in [-1,2]:
            for c1 in [-3,4]:
                for c2 in [-2,3]:
                    for x in [F(1,10),F(1,2),F(9,10)]:self.assertTrue(F(q.lo)<=c0+c1*x+c2*x*x<=F(q.hi))
    def test_quadratic_negative_domain_refused(self):
        with self.assertRaises(ValueError):b.quadratic(I(0),I(1),I(0),I(-1,1))
    def test_entropy_boundary_curvature(self):
        self.assertEqual(b.curvature(I(0,1)),4);self.assertLessEqual(F(b.curvature(I(0,'.01'))),F(10000,99));self.assertIsNone(b.curvature(I(0)))
    def test_exact_rational_spans(self):
        s=b.span(F(1,3),F(2,3));self.assertLessEqual(F(s.lo),F(1,3));self.assertGreaterEqual(F(s.hi),F(2,3))
    def test_boundary_points_are_finite(self):
        p,mu=nonideal()
        for x in [0,1]:
            for alt in [False,True]:
                s=b.state(I(x),I(0),p,mu,alt);self.assertTrue(s['v'].lo.is_finite());self.assertEqual(s['g'][0],[None,None])
    def test_closed_derivatives_match_AD_points(self):
        p,mu=nonideal()
        for x,w in [('.01','-2'),('.2','-.3'),('.5','0'),('.9','2')]:
            a=b.state(I(x),I(w),p,mu);ref=old.functional(I(x),I(w),p,mu,True,True)
            self.assertTrue(overlap(a['v'],ref.v))
            for j in range(2):self.assertTrue(overlap(I(*a['g'][j]),ref.g[j]))
            for i in range(2):
                for j in range(2):self.assertTrue(overlap(a['h'][i][j],ref.h[i][j]))
    def test_cell_Hessian_encloses_sample_derivatives(self):
        p,mu=nonideal();cell=b.state(I(0,'.3'),I('-.2','.2'),p,mu)
        for x in ['.001','.1','.3']:
            for w in ['-.2','0','.2']:
                point=old.functional(I(x),I(w),p,mu,True,True)
                self.assertLessEqual(cell['d'][0],point.h[0][0].lo)
                for i,j in [(0,1),(1,0),(1,1)]:self.assertLessEqual(cell['h'][i][j].lo,point.h[i][j].lo);self.assertGreaterEqual(cell['h'][i][j].hi,point.h[i][j].hi)
    def test_boundary_convexity_supports_ideal_minimum(self):
        p,mu=ideal()
        for alt in [False,True]:
            out=b.lower_bound([F(0),F(1),F(-1,8),F(1,8)],p,mu,[['.5','0']],alt);self.assertGreaterEqual(F(out['lower']),-F('0.0001'))
    def test_monotone_face_reduction(self):
        p,mu=ideal()
        for alt in [False,True]:
            out=b.lower_bound(list(map(F,['.1','.2','2','2.1'])),p,mu,[],alt);self.assertEqual(out['faces'],'0U1L')
    def test_fixed_boundary_face(self):
        p,mu=ideal();out=b.lower_bound([F(0),F(0),F(0),F(0)],p,mu,[]);self.assertTrue(F(out['lower'])>0)
    def test_global_analytic_fixture(self):
        p,mu=ideal();out=b.certificate(p,mu,[['.5','0']],protocol());self.assertEqual(out['status'],'CERTIFIED_EPSILON_PLANE');self.assertFalse(out['unresolved']);self.assertLessEqual(out['visited'],511)
    def test_attractive_global_fixture(self):
        # T2: a=b/2=0.5 with b=1; Fw has sign (e-1)*(13e^2+51e+28).
        p,mu=ideal();p.update(ao=I('.5'),aw=I('.5'),across=I('.5'),P=I(F(13,14)))
        value=b.state(I('.5'),I(0),p,['0','0'])['v']
        with localcontext(NEAR):m=str(((value.lo+value.hi)/2).quantize(D('1e-40')))
        out=b.certificate(p,[m,m],[['.5','0']],protocol());self.assertEqual(out['status'],'CERTIFIED_EPSILON_PLANE');self.assertGreater(out['visited'],1);self.assertFalse(out['unresolved'])
    def test_negative_plane_witness(self):
        p,mu=ideal();out=b.certificate(p,['.5','.5'],[['.5','0']],protocol());self.assertEqual(out['status'],'COUNTEREXAMPLE_TO_EPSILON_PLANE');self.assertLess(F(out['witness']['primary_value'][1]),-F('0.0001'))
    def test_zero_budget_is_indeterminate(self):
        p,mu=ideal();out=b.certificate(p,mu,[['.5','0']],protocol(0));self.assertEqual(out['status'],'INDETERMINATE_BUDGET');self.assertEqual(out['unresolved'],[''])
    def test_reference_positive_certificate(self):
        record,p,source=toy_record();out=r.check_case(record,p,source,protocol());self.assertEqual(out['errors'],[]);self.assertTrue(out['certified'])
    def test_reference_physical_promotion_denied(self):
        record,p,source=toy_record();record['empirical_validation']=True;out=r.check_case(record,p,source,protocol());self.assertIn('no_physical_or_exact_promotion',out['errors']);self.assertFalse(out['certified'])
    def test_reference_extra_claim_denied(self):
        record,p,source=toy_record();record['source_original_reduction_reproduced']=True;out=r.check_case(record,p,source,protocol());self.assertIn('case_shape',out['errors']);self.assertFalse(out['certified'])
    def test_reference_forged_bound_denied(self):
        record,p,source=toy_record();record['certificate']['leaves'][0]['lower']='1';out=r.check_case(record,p,source,protocol());self.assertIn('leaf_bound_readback',out['errors']);self.assertFalse(out['certified'])
    def test_reference_incomplete_promotion_is_structured(self):
        record,p,source=toy_record();record['certificate']['leaves']=[];record['certificate']['unresolved']=[''];record['candidate_global_gap_upper_G_over_RT']=None
        out=r.check_case(record,p,source,protocol());self.assertIn('complete_and_honest_status',out['errors']);self.assertFalse(out['certified'])


if __name__=='__main__':unittest.main()
