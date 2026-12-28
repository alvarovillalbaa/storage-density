from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import bounds
import record
import study


class CoexistenceBracketsTests(unittest.TestCase):
    def setUp(self):
        self.p = record.load(record.HERE/'protocol.json')
        self.profile = [[0,0],[Q(1,4),0],[Q(3,4),1],[1,1]]

    def test_closed_endpoints_and_reflection(self):
        gap,j = bounds.profile(Q(6),Q(1,2),self.profile,25)
        self.assertEqual(j,2)
        self.assertLess(gap[1],0)
        x,c = (list(map(Q,column)) for column in zip(*self.profile,strict=True))
        alternate,j2 = audit.integrals(Q(6),Q(1,2),x,[1-v for v in c])
        audit.contains(gap,alternate,'independent primitive at endpoints')
        self.assertEqual(j,j2)

    def test_reject_wrong_inventory_and_flat_profile(self):
        for m,knots in [(Q(2,5),self.profile),(Q(1,3),[[0,'1/3'],[1,'1/3']])]:
            with self.assertRaisesRegex(ValueError,'exact mass'):
                bounds.profile(Q(6),m,knots,25)

    def test_reject_unordered_mesh(self):
        with self.assertRaisesRegex(ValueError,'ordered knots'):
            bounds.profile(Q(6),Q(1,2),[[0,0],[0,1],[1,1]],25)

    def test_upper_certificate_improves_entropy_bound(self):
        w,m = Q(3),Q(1,5)
        b,k,form = bounds.upper(w,m,12)
        self.assertLess(b,2*w-k[1])
        self.assertTrue(all(v>0 for v in form))
        self.assertLess(b, Q(6,5))
        with self.assertRaisesRegex(ValueError,'canonical lower mean'):
            bounds.upper(w,Q(1,2),12)

    def test_witness_positive_and_strict(self):
        witness = bounds.witness(Q(6),Q(1,2),self.profile,self.p)
        critical = witness['profile_zero_stiffness_interval']
        self.assertTrue(0<witness['lower']<critical[0]<=critical[1])
        self.assertLess(critical[1]-critical[0],Q(1,10**16))

    def test_grid_relations_keep_equalities_unresolved(self):
        for b,status in [(0,'STRICTLY_BELOW'),(1,'ON_OR_INSIDE'),(2,'ON_OR_INSIDE'),(3,'STRICTLY_ABOVE')]:
            self.assertEqual(study.relation(Q(b),(Q(1),Q(2))),status)

    def test_sources_keep_all_views_and_first_witness(self):
        views,grid,guards,pairs = record.source(self.p)
        self.assertEqual((len(views),len(grid),len(guards),len(pairs)),(147,1470,360,10))
        a,b = pairs[0]
        w,m = Q(a['w']),Q(a['mean'])
        knots = record.load(record.HERE/'proposals.json')['profiles'][a['view_id']]['knots']
        upper,k,form = bounds.upper(w,m,12)
        witness = bounds.witness(w,m,knots,self.p)
        starts,ends = zip(*(tuple(map(Q,x['inherited_interval'])) for x in (a,b)),strict=True)
        inherited = max(starts),min(ends)
        proposed = witness['lower'],upper
        cell = record.load(record.HERE/'protocol.json')
        result = {'interaction':str(w),'lower_mean':str(m),'upper':str(upper),'views':[a['view_id'],b['view_id']],
                  'knots_sha256':record.digest(knots),'kappa_enclosure':k,'positive_form_diagonals_and_determinant':form,
                  'lower_witness':witness,'prior_common_interval':inherited,'refined_interval':proposed}
        self.assertEqual(audit.bound_pair(result,a,b,knots,cell),proposed)
        with self.assertRaisesRegex(ValueError,'strict Schur complement'):
            audit.bound_pair({**result,'upper':witness['lower']},a,b,knots,cell)


if __name__ == '__main__':
    unittest.main()
