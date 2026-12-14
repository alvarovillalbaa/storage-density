from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import record
import study


class CoexistenceTests(unittest.TestCase):
    def view(self, **changes):
        return {'view_id': 'test', 'w': '4', 'mean': '1/8',
                'new_critical_b_interval': ['0', '2'], 'parent_sufficient_boundary': ['2', '3'],
                'all_field_critical_status': record.OPEN, **changes}

    def test_ramp_mass_and_bound(self):
        ramp = study.ramp(Q(4), Q(1, 8), Q(2))
        self.assertGreater(audit.verify_ramp(ramp, Q(4), Q(1, 8), Q(2)), 0)
        self.assertEqual(ramp['slope_lower'], Q(3, 4))
        self.assertEqual(ramp['composition_interval_at_lower_mean'][0], Q(29, 256))

    def test_reflected_means_reuse_bound(self):
        left = study.classify(self.view(), 48)
        right = study.classify(self.view(mean='7/8'), 48)
        for key in ('ramp', 'separation', 'critical_interval'):
            self.assertEqual(left[key], right[key])
        audit.verify_view(self.view(mean='7/8'), record.old.prior.pack(right), 48)

    def test_zero_parent_lower_becomes_positive_and_attained(self):
        row = study.classify(self.view(), 48)
        self.assertEqual(row['coexistence_status'], record.COEXISTS)
        self.assertGreater(row['critical_interval'][0], 0)
        self.assertGreater(row['separation']['excursion_toward_half_strict_lower'], 0)
        self.assertGreater(row['separation']['composition_variance_strict_lower'], 0)

    def test_no_strict_margin_preserves_uncertainty(self):
        v = self.view(mean='1/3', new_critical_b_interval=['7/2', '15/4'],
                      parent_sufficient_boundary=['7/2', '4'])
        row = study.classify(v, 48)
        self.assertEqual(row['coexistence_status'], record.UNRESOLVED)
        self.assertIsNone(row['separation'])
        audit.verify_view(v, row, 48)

    def test_exact_bisection_endpoint(self):
        proof = study.separation(Q(4), Q(1, 6), Q(7, 2), 48)
        self.assertEqual(proof['peak_at_lower_mean_exceeds_root_in'][0], Q(1, 3))
        self.assertEqual(proof['excursion_toward_half_strict_lower'], Q(1, 6))
        audit.verify_separation(proof, Q(4), Q(1, 6), Q(7, 2), 48)

    def test_half_and_zero_remain_separate(self):
        for m, bounds, state in [
            ('1/2', ['4', '4'], record.HALF_POSITIVE),
            ('1/100', ['0', '0'], record.ZERO),
        ]:
            with self.subTest(state=state):
                v = self.view(mean=m, new_critical_b_interval=bounds, all_field_critical_status=state)
                row = study.classify(v, 48)
                self.assertIsNone(row['separation'])
                audit.verify_view(v, row, 48)

    def test_forged_ramp_and_critical_witnesses_refused(self):
        v = self.view()
        valid = study.classify(v, 48)
        audit.verify_view(v, valid, 48)
        for label, mutate in [
            ('mean', lambda x: x.update(mean='1/5')),
            ('plateau', lambda x: x['ramp']['plateau_lengths'].__setitem__(0, '0')),
            ('ramp-energy', lambda x: x['ramp'].update(strict_negative_energy_b='1/2')),
            ('slope', lambda x: x['ramp'].update(slope_lower='1')),
            ('root', lambda x: x['separation']['peak_at_lower_mean_exceeds_root_in'].__setitem__(0, '0')),
            ('excursion', lambda x: x['separation'].update(excursion_toward_half_strict_lower='1/2')),
            ('variance', lambda x: x['separation'].update(composition_variance_strict_lower='1')),
            ('status', lambda x: x.update(coexistence_status=record.UNRESOLVED)),
        ]:
            with self.subTest(label=label):
                altered = deepcopy(valid)
                mutate(altered)
                with self.assertRaises(AssertionError):
                    audit.verify_view(v, altered, 48)
