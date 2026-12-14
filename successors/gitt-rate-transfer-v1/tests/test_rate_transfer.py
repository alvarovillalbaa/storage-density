import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run import calibrate, classify
from verify_transfer import check_calibration
sys.path.pop(0)


def row(label, pulse, residual, cap):
    return {'rest_label_minutes': label, 'pulse': pulse, 'budget_V': residual,
            'fits': [{'rate_upper_V_per_s': cap}]}


class RateTransfer(unittest.TestCase):
    def test_held_out_record_cannot_raise_its_own_cap(self):
        records = [row(4, 1, '1/2000', '1'), row(4, 2, '1/2000', '2'),
                   row(8, 1, '1/2000', '4'), row(10, 2, '1/2000', '4'),
                   row(4, 1, '1/1000', '20'), row(8, 1, '1/1000', '10')]
        labels, families = [4, 8, 10], ['COMMON']
        first = calibrate(records, labels, families)
        expected = {'cap_V_per_s': '4', 'training_roles': 2,
                    'maximizers': [[8, 1, '1/2000'], [10, 2, '1/2000']]}
        self.assertEqual(first[4, '1/2000', 'COMMON'], expected)
        revised = copy.deepcopy(records)
        revised[0]['fits'][0]['rate_upper_V_per_s'] = '1000'
        second = calibrate(revised, labels, families)
        self.assertEqual(second[4, '1/2000', 'COMMON'], expected)
        self.assertEqual(second[8, '1/2000', 'COMMON']['cap_V_per_s'], '1000')
        cards = [{'record': held, 'budget_V': residual, 'family': family, **card}
                 for (held, residual, family), card in first.items()]
        check_calibration({'record_labels_minutes': labels}, families, {'rows': records}, cards)
        cards[0]['maximizers'] = [[4, 1, cards[0]['budget_V']]]
        with self.assertRaisesRegex(ValueError, 'only other records'):
            check_calibration({'record_labels_minutes': labels}, families, {'rows': records}, cards)

    def test_compatible_excluded_and_indeterminate_bounds(self):
        box, ratios = [('-3', None), ('-1', None)], ['0', '0']
        cap_row = (('active', 1, 0), Q(1), Q(0), Q(0), Q(1))
        inner, outer = ([], [cap_row]), ([], [cap_row])

        def prior(low, high):
            return {'endpoints': [{'point_V_per_sqrt_s': [x, '0'], 'outer_slope_V_per_sqrt_s': x}
                                  for x in (low, high)]}

        earlier = {'projections': [prior('1', '3/2'), prior('1', '3')]}
        fit = classify(box, ratios, inner, outer, Q(2), earlier)
        self.assertEqual(fit['width_fraction_of_uncapped'], [Q(1, 2)] * 2)
        refused = classify(box, ratios, inner, outer, Q(1, 2), earlier)
        self.assertEqual(refused, {'status': 'EXCLUDED', 'outer_supports': [('active', 1, 0)]})
        loose = ([], [(('active', 1, 0), Q(1), Q(0), Q(1), Q(1))])
        uncertain = classify(box, ratios, inner, loose, Q(1, 2), earlier)
        self.assertEqual(uncertain['status'], 'INDETERMINATE')
        self.assertEqual(uncertain['inner_supports'], [('active', 1, 0)])
