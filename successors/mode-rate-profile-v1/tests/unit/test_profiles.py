"""Small synthetic controls, never the complete source profile matrix."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record

P = record.load(record.HERE / 'protocol.json')
BUDGET = F(P['budget_V'])


def fixture(mass=F(1, 5), current=F(4)):
    alpha = [F(i, 4) for i in range(5)]
    modes = [{'mass_V': str(mass), 'finite_x': str(current)}, {'mass_V': '1/50', 'finite_x': '2'}]
    bounds, y = [], []
    for a in alpha:
        lo = hi = F(31, 10)
        for m in modes:
            left, right = audit.numeric.ratio(a, F(m['finite_x']))
            lo += F(m['mass_V']) * left
            hi += F(m['mass_V']) * right
        bounds.append([(lo * (1 << 40)).__floor__(), (hi * (1 << 40)).__ceil__()])
        y.append((lo + hi) / 2)
    primal = {'finite_modes': modes, 'prediction_enclosures': bounds, 'prediction_enclosure_dyadic_bits': 40,
        'anchor_last_oriented_V': '31/10', 'offset_relative_to_last_V': '0'}
    return alpha, y, primal, kernel.base_intervals(alpha, primal, modes[0])


def sides(mass=F(1, 5), current=F(4)):
    a, y, primal, b = fixture(mass, current)
    return a, y, primal, b, [kernel.side(a, y, b, primal, 0, d, P) for d in ['LOWER_RATE', 'UPPER_RATE']]


class ProfileControls(unittest.TestCase):
    def test_01_endpoint_values(self):
        for x in [F(0), F(1, 10), F(128), None]:
            self.assertEqual(kernel.numeric.ratio(F(0), x), (F(1), F(1)))
            self.assertEqual(kernel.numeric.ratio(F(1), x), (F(0), F(0)))

    def test_02_limit_values(self):
        self.assertEqual(kernel.numeric.ratio(F(1, 4), F(0)), (F(3, 4), F(3, 4)))
        self.assertEqual(kernel.numeric.ratio(F(1, 4), None), (F(0), F(0)))

    def test_03_strict_monotonicity_interior(self):
        intervals = [kernel.numeric.ratio(F(1, 4), x) for x in [F(0), F(1), F(4), F(128), None]]
        self.assertTrue(all(left[0] > right[1] for left, right in zip(intervals, intervals[1:])))

    def test_04_known_feasible_baseline(self):
        a, y, primal, b = fixture()
        c = kernel.endpoint(a, y, b, F(1, 5), F(4), BUDGET)
        self.assertTrue(c['feasible'])
        audit.check_card(c, a, y, audit.bases_for(a, primal, primal['finite_modes'][0]), F(1, 5), F(4), BUDGET)

    def test_05_isolated_remainder_contains_other_mode(self):
        a, y, primal, b = fixture()
        for x, (lo, hi) in zip(a, b):
            left, right = audit.numeric.ratio(x, F(2))
            self.assertLessEqual(lo, F(31, 10) + F(1, 50) * left)
            self.assertGreaterEqual(hi, F(31, 10) + F(1, 50) * right)

    def test_06_small_mass_all_rates(self):
        a, y, primal, b, ss = sides(F(1, 10000))
        self.assertEqual([s['status'] for s in ss], ['LIMIT_COMPATIBLE'] * 2)
        self.assertEqual(audit.classify(*ss), 'ALL_POSITIVE_RATES')

    def test_07_fast_ray(self):
        *_, ss = sides(current=F(256))
        self.assertEqual(ss[1]['status'], 'LIMIT_COMPATIBLE')
        self.assertEqual(audit.classify(*ss), 'UNBOUNDED_FAST_RAY')

    def test_08_slow_ray(self):
        *_, ss = sides(current=F(1, 1 << 32))
        self.assertEqual(ss[0]['status'], 'LIMIT_COMPATIBLE')
        self.assertEqual(audit.classify(*ss), 'UNBOUNDED_SLOW_RAY')

    def test_09_bounded_profile_certified_independently(self):
        a, y, primal, b, ss = sides()
        self.assertEqual([s['status'] for s in ss], ['BOUNDARY_ENCLOSED'] * 2)
        ab = audit.bases_for(a, primal, primal['finite_modes'][0])
        for s, direction in zip(ss, ['LOWER_RATE', 'UPPER_RATE']):
            audit.check_side(record.pack(s), a, y, ab, F(1, 5), F(4), direction, BUDGET, P)

    def test_10_current_in_inner_interval(self):
        *_, ss = sides(current=F(13, 3))
        self.assertLessEqual(ss[0]['inner_x'], F(13, 3))
        self.assertGreaterEqual(ss[1]['inner_x'], F(13, 3))

    def test_11_replay_uses_captured_proposals(self):
        a, y, primal, b, ss = sides()
        with patch.object(kernel, 'root_proposal', side_effect=AssertionError('discovery forbidden')):
            for s in ss:
                replay = kernel.side(a, y, b, primal, 0, s['direction'], P, s['proposal'], allow_discovery=False)
                self.assertEqual(record.encoded(s), record.encoded(replay))

    def test_12_missing_captured_proposal_refused(self):
        a, y, primal, b = fixture()
        with self.assertRaises(AssertionError):
            kernel.side(a, y, b, primal, 0, 'LOWER_RATE', P, allow_discovery=False)

    def test_13_zero_mass_refused(self):
        a, y, primal, b = fixture()
        with self.assertRaises(AssertionError):
            kernel.base_intervals(a, primal, {'mass_V': '0', 'finite_x': '4'})

    def test_14_nonpositive_current_refused(self):
        a, y, primal, b = fixture()
        for rate in ['0', '-1']:
            with self.assertRaises(AssertionError):
                kernel.base_intervals(a, primal, {'mass_V': '1/5', 'finite_x': rate})

    def test_15_missing_parent_point_refused(self):
        a, y, primal, b = fixture()
        primal['prediction_enclosures'].pop()
        with self.assertRaises(AssertionError):
            kernel.base_intervals(a, primal, primal['finite_modes'][0])

    def test_16_understated_endpoint_refused(self):
        a, y, primal, b = fixture()
        c = record.pack(kernel.endpoint(a, y, b, F(1, 5), F(0), BUDGET))
        c['error_upper_V'], c['feasible'] = '0', True
        with self.assertRaises(AssertionError):
            audit.check_card(c, a, y, b, F(1, 5), F(0), BUDGET)

    def test_17_wrong_outer_direction_refused(self):
        a, y, primal, b, ss = sides()
        c = deepcopy(record.pack(ss[0]['attempts'][-1]['outer']))
        c['direction'] = 'UPPER_RATE'
        with self.assertRaises(AssertionError):
            audit.check_outer(c, a, y, b, F(1, 5), F(c['x']), c['source_index'], 'LOWER_RATE', BUDGET)

    def test_18_false_exclusion_refused(self):
        a, y, primal, b = fixture()
        c = record.pack(kernel.outside(a, y, b, F(1, 5), F(4), 1, 'LOWER_RATE', BUDGET))
        c['margin_lower_V'], c['excluded'] = '1', True
        with self.assertRaises(AssertionError):
            audit.check_outer(c, a, y, b, F(1, 5), F(4), 1, 'LOWER_RATE', BUDGET)

    def test_19_unresolved_classification_is_not_closed(self):
        s = {'status': 'UNRESOLVED_CLOSURE'}
        self.assertEqual(audit.classify(s, {'status': 'LIMIT_COMPATIBLE'}), 'PROFILE_PARTIALLY_ENCLOSED')

    def test_20_limits_do_not_admit_physics_or_parameter_box(self):
        limits = P['limits']
        for key in ['physical_RC_identified', 'physical_equilibrium_identified', 'original_amplitude_or_asymptote_fixed',
                'simultaneous_parameter_box', 'global_refit_exclusions', 'confidence_or_metrology_intervals', 'floating_discovery_replayed']:
            self.assertIs(limits[key], False)


if __name__ == '__main__':
    unittest.main()
