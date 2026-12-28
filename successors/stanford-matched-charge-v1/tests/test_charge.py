from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from charge import SCALE, decompose, reconstruct
from run import paired_record


def trace(*rows):
    return reconstruct([tuple(int(Q(v) * SCALE) for v in r) for r in rows])


class ChargeDomainTest(unittest.TestCase):
    def test_exact_same_charge_decomposition(self):
        a = trace((0, 4, 1), (3600, 3, 1), (7200, 2, 1))
        b = trace((0, 4, 2), (900, 3, 2), (3600, 2, 2))
        answer = paired_record(a, b, 3 * SCALE, None, 48)
        self.assertEqual(answer['common_charge_Ah'], (Q(1, 2),) * 2)
        self.assertEqual(answer['voltage_contribution_Wh'], (Q(1, 8),) * 2)
        self.assertEqual(answer['charge_reach_contribution_Wh'], (Q(13, 8),) * 2)
        self.assertTrue(answer['charge_dominance_certified'])

    def test_immediate_stop_has_no_common_charge_contribution(self):
        a = trace((0, 4, 1), (3600, 3, 1))
        b = trace((0, 3, 3), (900, 2, 2))
        result = paired_record(a, b, 3 * SCALE, None, 48)
        self.assertEqual(result['voltage_contribution_Wh'], (0, 0))
        self.assertEqual(result['charge_reach_contribution_Wh'], (Q(7, 2),) * 2)

    def test_charge_inversion_contains_known_nondyadic_root(self):
        a = trace((0, '3.6', '1.1'), (3600, '2.7', '2.5'))
        exact_charge, exact_energy = a.partial(0, Q(1, 3))
        low, high = a.at_charge(exact_charge, 48)
        self.assertTrue(low <= exact_energy <= high)
        self.assertLess(high - low, Q('1e-12'))

    def test_voltage_difference_bounds_cover_unequal_charge_cases(self):
        a = trace((0, 4, 1), (3600, 3, 1))
        b = trace((0, '3.5', 1), (3600, '3.5', 1))
        left = (Q(1, 5), Q(4, 5))
        right = (Q(3, 10), Q(9, 10))
        state = decompose(a, b, left, right, (0, 4), (0, 4), 48)
        self.assertEqual(state['common_charge_Ah'], (Q(1, 5), Q(4, 5)))
        for q in range(2, 9):
            value = a.partial(0, Q(q, 10))[1] - b.partial(0, Q(q, 10))[1]
            self.assertLessEqual(state['voltage_contribution_Wh'][0], value)
            self.assertLessEqual(value, state['voltage_contribution_Wh'][1])


if __name__ == '__main__':
    unittest.main()
