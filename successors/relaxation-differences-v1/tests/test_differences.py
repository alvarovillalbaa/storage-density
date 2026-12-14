from fractions import Fraction as F
from math import factorial
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit
import model
import records


class DifferenceControls(unittest.TestCase):
    def setUp(self):
        self.t = [F(0), F(1, 7), F(2), F(5, 2), F(4)]

    def test_weights_annihilate_constant(self):
        self.assertEqual(sum(model.weights(self.t)), 0)

    def test_weights_unit_l1(self):
        self.assertEqual(sum(map(abs, model.weights(self.t))), 1)

    def test_annihilate_lower_polynomials(self):
        w = model.weights(self.t)
        for degree in range(4):
            self.assertEqual(sum(a * t ** degree for a, t in zip(w, self.t)), 0)

    def test_newton_polynomial_leading_coefficient(self):
        self.assertEqual(audit.divided(self.t, [t ** 4 for t in self.t]), 1)

    def test_newton_matches_barycentric_coefficients(self):
        self.assertEqual(model.weights(self.t), audit.coefficients(tuple(self.t))[0])

    def test_time_origin_invariance(self):
        self.assertEqual(model.weights(self.t), model.weights([t + 17 for t in self.t]))

    def test_positive_time_unit_invariance(self):
        self.assertEqual(model.weights(self.t), model.weights([t * 3600 for t in self.t]))

    def test_duplicate_time_refused(self):
        with self.assertRaises(ValueError):
            model.weights([0, 1, 1, 2])

    def test_descending_time_refused(self):
        with self.assertRaises(ValueError):
            model.weights([0, 1, -1, 2])

    def test_invalid_stride_refused(self):
        with self.assertRaises(ValueError):
            model.group(self.t, self.t, 3, 0)

    def test_short_stencil_refused(self):
        with self.assertRaises(ValueError):
            model.group(self.t, self.t, 4, 2)

    def test_positive_spectrum_zero_bound(self):
        ts = list(map(F, range(61)))
        ys = [F(3) + F(1, 2) ** i + 2 * F(1, 3) ** i for i in range(61)]
        for k in (3, 4):
            for stride in (1, 5, 15):
                r = model.group(ts, ys, k, stride)
                self.assertEqual(r['maximum_necessary_error_V'], 0)
                self.assertEqual(r['negative_margins'], 0)

    def test_constant_curve_no_false_refusal(self):
        r = model.group(self.t, [F(7)] * 5, 4, 1)
        self.assertEqual(r['maximum_necessary_error_V'], 0)
        self.assertEqual(r['critical_witness']['source_indices'], [0, 1, 2, 3, 4])

    def test_authored_counterexample_exact_bound(self):
        inp = records.load(records.HERE / 'inputs.json')
        r = model.counterexample(inp)
        self.assertEqual(r['third_order_test']['maximum_necessary_error_V'], F(1, 3600))

    def test_counterexample_independent_reconstruction(self):
        inp = records.load(records.HERE / 'inputs.json')
        self.assertEqual(model.counterexample(inp), audit.counterexample(inp))

    def test_single_halfspace_sharp_and_budget_boundary(self):
        r = model.group([F(0), F(1), F(2), F(3)], [F(4), F(3), F(2), F(3, 2)], 3, 1)
        w = r['critical_witness']
        eta = r['maximum_necessary_error_V']
        self.assertGreater(eta, 0)
        ys = [F(4), F(3), F(2), F(3, 2)]
        self.assertEqual(sum(a * (y + e) for a, y, e in zip(w['normalized_signed_coefficients'], ys, w['single_halfspace_attaining_perturbations_V'])), 0)
        self.assertLess(eta - F(1, 10**12), eta)

    def test_irregular_clock_changes_weights(self):
        self.assertNotEqual(model.weights([0, 1, 2, 3]), model.weights([0, F(11, 10), 2, 3]))

    def test_shifted_source_indices_and_digest_agree(self):
        ys = [F(4) - 2 * t + t * t / 4 + t ** 3 / 100 for t in self.t]
        self.assertEqual(model.group(self.t, ys, 3, 1, 720), audit.scan(self.t, ys, 3, 1, 720))


if __name__ == '__main__':
    unittest.main()
