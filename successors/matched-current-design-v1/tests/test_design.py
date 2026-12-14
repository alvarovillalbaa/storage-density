from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import common
import design
import audit

class FeatureTests(unittest.TestCase):
    def test_complete_combinatorial_input_library(self):
        p=design.patterns();self.assertEqual(len(p),924);self.assertEqual(len(set(p)),924);self.assertEqual(p,sorted(p))

    def test_all_declared_patterns_match_resources(self):
        for p in design.patterns():self.assertEqual(design.resources(p)['charge_As'],600)

    def test_wrong_high_count_denied(self):
        with self.assertRaises(ValueError):design.resources('1'*12)

    def test_invalid_retention_denied(self):
        for a in (0,1,-1):
            with self.assertRaises(ValueError):design.features('10',a)

    def test_nonbinary_input_denied(self):
        with self.assertRaises(ValueError):design.features('12',Q(1,2))

    def test_held_step_has_exact_filter(self):
        y,_=design.features('10',Q(1,2));self.assertEqual(y,[Q(1),Q(1,2)])

    def test_initial_state_feature_is_anchored_gain(self):
        _,cols=design.features('10',Q(1,2));self.assertEqual(cols[3],[Q(1,2),Q(3,4)])

    def test_planned_charge_not_observed_capacity(self):
        for p in ('111111000000','000000111111','101010101010'):
            _,cols=design.features(p,Q(3,4));self.assertEqual(cols[0][-1],1)

    def test_direct_convolution_matches_held_recurrence(self):
        for p in ('111111000000','000000111111','101010101010'):
            for a in (Q(1,2),Q(7,8)):self.assertEqual(design.features(p,a),audit.columns(p,a))

    def test_amplitude_changes_target_quadratically(self):
        a,cols=design.features('101010101010',Q(1,2),1);b,_=design.features('101010101010',Q(1,2),2)
        self.assertEqual(design.profile(b,cols)[0],4*design.profile(a,cols)[0])

class ProfileTests(unittest.TestCase):
    def test_constant_current_has_zero_free_initial_information(self):
        y,c=design.features('1'*12,Q(3,4));self.assertEqual(design.profile(y,c)[0],0)

    def test_unconstrained_residual_is_nonnegative(self):
        y,c=design.features('101010101010',Q(7,8));self.assertGreaterEqual(design.profile(y,c)[0],0)

    def test_free_initial_cannot_increase_information(self):
        r=design.evaluate('101010101010',[Q(1,2),Q(15,16)])
        self.assertTrue(all(a>=b for a,b in zip(r['gain_known_initial_A2'],r['gain_free_initial_A2'])))

    def test_independent_normal_equations_match(self):
        y,c=design.features('111111000000',Q(15,16));self.assertEqual(design.profile(y,c),audit.normal_profile(y,c))

    def test_dependent_nuisance_columns_are_retained_as_rank_deficiency(self):
        y=[Q(1),Q(2),Q(4)];cols=[[Q(1)]*3,[Q(2)]*3]
        self.assertEqual(design.profile(y,cols),audit.normal_profile(y,cols));self.assertEqual(design.profile(y,cols)[1],1)

    def test_zero_nuisance_column_is_unobserved(self):
        result=design.profile([Q(1),Q(2)],[[Q(0),Q(0)]])
        self.assertEqual(result,(Q(5,2),0))

    def test_column_scaling_does_not_change_profile(self):
        y,c=design.features('010101010101',Q(3,4));scaled=[[3*x for x in col] for col in c]
        self.assertEqual(design.profile(y,c),design.profile(y,scaled))

    def test_column_permutation_does_not_change_profile(self):
        y,c=design.features('010101010101',Q(3,4));self.assertEqual(design.profile(y,c),design.profile(y,c[::-1]))

    def test_target_in_nuisance_span_is_exact_zero(self):
        self.assertEqual(design.profile([Q(1),Q(2)],[[Q(2),Q(4)]])[0],0)

    def test_rank_zero_independent_projection(self):self.assertEqual(audit.normal_profile([Q(1),Q(2)],[]),(Q(5,2),0))

    def test_mismatched_rows_denied(self):
        for solver in (design.profile,audit.normal_profile):
            with self.assertRaises(ValueError):solver([Q(1),Q(2)],[[Q(1)]])

class SelectionTests(unittest.TestCase):
    def test_all_maximizing_ties_retained(self):
        rows=[{'pattern':'a','score':Q(1)},{'pattern':'b','score':Q(2)},{'pattern':'c','score':Q(2)}]
        self.assertEqual(design.optimum(rows,'score'),{'gain_A2':Q(2),'all_maximizing_patterns':['b','c']})

    def test_zero_optimum_not_excluded(self):self.assertEqual(design.optimum([{'pattern':'a','score':Q(0)}],'score')['gain_A2'],0)

    def test_empty_library_denied(self):
        with self.assertRaises(ValueError):design.optimum([],'score')

    def test_duplicate_json_key_denied(self):
        with self.assertRaises(ValueError):common.pairs([('a',1),('a',2)])

if __name__=='__main__':unittest.main()
