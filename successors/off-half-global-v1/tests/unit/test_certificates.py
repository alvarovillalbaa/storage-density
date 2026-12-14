from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import record
import study


class CertificateTests(unittest.TestCase):
    def test_exact_boundary_and_analytic_certificate(self):
        self.assertEqual(study.local_boundary(Q(3),Q(1,2)),2)
        self.assertEqual(study.analytic(Q(1,2),Q(2))['global_quartic_margin'],Q(4,3))
        for m in (Q(3,8),Q(5,8)):
            self.assertEqual(study.analytic(m,Q(3)),audit.analytic(m,Q(3)))

    def test_bernstein_checks_interior(self):
        self.assertLess(study.bernstein_lower([Q(1,8),-1,1],Q(0),Q(1),4),0)
        self.assertEqual(study.bernstein_lower([Q(2),Q(3)],Q(1),Q(2),4),5)

    def test_entropy_value_and_curvature_independent(self):
        self.assertEqual(study.entropy(Q(2,7),5),audit.lower_entropy(Q(2,7),5))
        self.assertEqual(study.entropy(Q(1,3),2)[0][4],Q(4,3))

    def test_exact_scaled_polynomial_matches_values(self):
        m,b,terms = Q(2,5), Q(5), 3
        r,s = Q(3,10),Q(1,17)
        poly,cost = study.lower_polynomial(m,b,terms,(r,s))
        p,_ = audit.lower_entropy(m,terms)
        for a in (Q(0),Q(1,50),Q(1,8)):
            self.assertEqual(sum(y*a**k for k,y in enumerate(poly)),audit.value_at(a,b,r,s,p,cost))
        q = audit.interpolation_lower(m,b,r,s,terms,Q(0),Q(1,8),16)
        self.assertEqual(q,(study.bernstein_lower(poly,Q(0),Q(1,8),16),cost))

    def test_zero_amplitude_has_regular_limit(self):
        m,b = Q(1,2),Q(4)
        poly,cost = study.lower_polynomial(m,b,2,(Q(0),Q(0)))
        self.assertEqual(cost,0)
        self.assertEqual(poly[0],Q(1,2))

    def test_refuses_noncoercive_higher_modes(self):
        with self.assertRaisesRegex(ValueError,'higher-mode curvature'):
            study.lower_polynomial(Q(1,4),Q(1,100),2,(Q(1),Q(0)))

    def test_exact_cover_and_certificate_refusals(self):
        protocol = {'bernstein_degree':16,'max_interval_splits':3,'positivity_floor':'1/100'}
        m,b,terms = Q(2,5),Q(10),3
        proposals = [(Q(1,50),Q(0)),(Q(1,65),Q(0))]
        cells = study.finite(m,b,terms,proposals,protocol)
        self.assertTrue(all(audit.check_cells(cells,m,b,terms,proposals,protocol)))
        for key,value in [('positive',False),('a',['1/100','2/5']),('lower_times_million',1)]:
            forged = deepcopy(cells)
            forged[0]['subintervals'][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit.check_cells(forged,m,b,terms,proposals,protocol)
