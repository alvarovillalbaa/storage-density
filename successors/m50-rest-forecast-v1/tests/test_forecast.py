from decimal import Decimal, localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from forecast import Point, estimate, kernel
from run import evaluate_cell, select


def point(t, v):
    return Point(Q(t), Q(v), Q(25), Q(25))


def record(cell, rate, end):
    return {'cell': cell, 'current_A': rate, 'prefix': (point(1, '3.0'), point(10, '3.1')),
            'reference': (point(20, end), point(30, end))}


class ForecastTest(unittest.TestCase):
    def test_prefix_never_interpolates_from_future(self):
        points = [point(10, '3.0'), point(30, '3.2')]
        self.assertEqual(select(points, 20, 30, causal=True), points[0])
        self.assertEqual(select(points, 20, 30, causal=False), point(20, '3.1'))
        with self.assertRaisesRegex(ValueError, 'interpolation bracket'):
            select(points, 40, 30, causal=False)

    def test_exponential_known_amplitude_and_negative_projection(self):
        with localcontext() as context:
            context.prec = 60
            anchor = 4 + 2 * kernel('exponential', 30, Q(60))
            early = 4 + 2 * kernel('exponential', 30, Q(15))
            forecast, _ = estimate((point(15, early), point(60, anchor)), 'exponential', 30, (120,))
            self.assertLess(abs(forecast[0] - (4 + 2 * kernel('exponential', 30, Q(120)))), Decimal('1e-55'))
            falling = (point(15, '3.1'), point(60, '3.0'))
            self.assertEqual(estimate(falling, 'exponential', 30, (120,))[0], (3,))

    def test_target_future_changes_leave_all_forecasts_unchanged(self):
        design = {'tau_grid_s': (5, 15), 'forecast_targets_s': (20, 30)}
        donors = [record('02', 5, '3.2'), record('03', 5, '3.3')]
        first = record('04', 5, '3.4')
        changed = record('04', 5, '4.0')
        self.assertEqual(evaluate_cell([first], donors, design), evaluate_cell([changed], donors, design))
        outputs = evaluate_cell([first], donors, design)[1][0]
        self.assertEqual(outputs['same_current_donor'][1], (Decimal('3.25'), Decimal('3.25')))
        with self.assertRaisesRegex(ValueError, 'disjoint'):
            evaluate_cell([first], [*donors, changed], design)


if __name__ == '__main__':
    unittest.main()
