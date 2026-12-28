"""T2 circuit/excitation identities and nuisance/positivity counterexamples."""

from decimal import Decimal as D, localcontext
import ast
import math
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import common
import kernel
import audit


SETTINGS = {'primary_projection': {'relative_rank_guard': 1e-12, 'orthogonality_guard': 1e-8},
            'signed_perturbation_fraction': 0.1, 'authored_model_voltage_RMS_difference_budget_V': 0.01}


class ExcitationControls(unittest.TestCase):
    def test_constant_current_is_confounded_with_unknown_initial_state(self):
        gains = [-math.expm1(-t / 100) for t in (1, 10, 50, 100, 500)]
        result = kernel.scalar_information([[2 * g] for g in gains], gains)
        self.assertAlmostEqual(result['initial_compensation_A'], 2)
        self.assertLess(result['retained_scalar_sensitivity'], 1e-14)

    def test_varying_drive_leaves_nonzero_conditional_information(self):
        result = kernel.scalar_information([[0.1], [0.2], [0.8], [0.9]], [0.1, 0.2, 0.4, 0.8])
        self.assertGreater(result['retained_scalar_sensitivity'], 0.1)
        self.assertLess(result['retained_scalar_sensitivity'], 1)

    def test_zero_gain_is_not_identified(self):
        with self.assertRaises(ValueError): kernel.scalar_information([[1.], [2.]], [0., 0.])

    def test_initial_gain_preserves_the_anchor(self):
        self.assertEqual(-math.expm1(-0.0), 0)
        for offset in (-1., 0., 1.): self.assertEqual(4.1 + offset * -math.expm1(-0.0), 4.1)

    def test_initial_projection_is_orthogonal(self):
        g = [0.1, 0.5, 0.9]; rows = [[1., 3.], [2., -2.], [5., 4.]]
        reduced, _ = kernel.eliminate_initial(rows, g)
        for j in range(2): self.assertAlmostEqual(kernel.dot(g, [r[j] for r in reduced]), 0, places=14)

    def test_initial_projection_cannot_increase_column_norm(self):
        g = [0.1, 0.5, 0.9]; rows = [[1., 3.], [2., -2.], [5., 4.]]
        reduced, _ = kernel.eliminate_initial(rows, g)
        for j in range(2): self.assertLessEqual(kernel.dot([r[j] for r in reduced], [r[j] for r in reduced]), kernel.dot([r[j] for r in rows], [r[j] for r in rows]))

    def test_qr_projection_recovers_known_linear_combination(self):
        rows = [[float(x), float(x * x), 2 * x + 3 * x * x] for x in range(1, 8)]
        result = kernel.qr_profile([rows], 1e-12)
        self.assertAlmostEqual(result['background_compensation_per_ohm'][0], 2, places=12)
        self.assertAlmostEqual(result['background_compensation_per_ohm'][1], 3, places=12)
        self.assertLess(result['profile_RMS_V_per_ohm'], 1e-12)

    def test_unobserved_background_is_reported(self):
        result = kernel.qr_profile([[[0., 1., 2.], [0., 2., 3.], [0., 3., 7.]]], 1e-12)
        self.assertEqual(result['unobserved_background_columns'], [0])
        self.assertEqual(result['background_compensation_per_ohm'][0], 0)

    def test_rank_refusal_is_retained_instead_of_a_ridge(self):
        with self.assertRaises(ArithmeticError): kernel.qr_profile([[[1., 2., 1.], [2., 4., 3.], [3., 6., 1.]]], 1e-12)

    def test_equal_record_weight_does_not_reward_more_samples(self):
        a = [[1., 1.], [2., 4.]]; b = [[1., 5.], [2., 2.], [3., 6.]]
        first = kernel.qr_profile([a, b], 1e-12)
        repeated = kernel.qr_profile([a * 5, b], 1e-12)
        self.assertAlmostEqual(first['background_compensation_per_ohm'][0], repeated['background_compensation_per_ohm'][0], places=13)
        self.assertAlmostEqual(first['profile_RMS_V_per_ohm'], repeated['profile_RMS_V_per_ohm'], places=13)

    def test_separate_gram_route_agrees_on_authored_full_rank_data(self):
        blocks = [[[1., 0., 3.], [0., 1., 4.], [1., 1., 8.], [2., -1., 0.]]]
        primary = kernel.qr_profile(blocks, 1e-12)
        with localcontext() as ctx:
            ctx.prec = 80
            c, rms, zero = audit.gram_projection([[[D.from_float(x) for x in row] for row in blocks[0]]])
        self.assertFalse(zero)
        for a, b in zip(primary['background_compensation_per_ohm'], c): self.assertAlmostEqual(a, float(b), places=13)
        self.assertAlmostEqual(primary['profile_RMS_V_per_ohm'], float(rms), places=13)

    def test_nonnegative_boundary_denies_one_signed_witness(self):
        result = kernel.profile_case([[[1., 1.], [2., 2.], [3., 3.]]], [[0.1, 0.2, 0.3]], 'known_zero', [0., 1.], SETTINGS)
        witnesses = result['signed_witnesses']
        self.assertTrue(witnesses[0]['passive_coefficient_card_admitted'])
        self.assertFalse(witnesses[1]['passive_coefficient_card_admitted'])
        self.assertFalse(witnesses[1]['admitted_parametric_nonseparation_witness'])

    def test_known_initial_card_has_no_free_state_compensation(self):
        result = kernel.profile_case([[[1., 1.], [2., 3.], [3., 2.]]], [[0.1, 0.2, 0.3]], 'known_zero', [1., 1.], SETTINGS)
        self.assertEqual(result['initial_polarization_direction_A'], [0.])

    def test_unknown_initial_profile_reduces_information(self):
        rows = [[float(j), math.sin(j), float(j * j)] for j in range(1, 9)]; g = [-math.expm1(-j / 2) for j in range(1, 9)]
        known = kernel.profile_case([rows], [g], 'known_zero', [1., 1., 1.], SETTINGS)
        free = kernel.profile_case([rows], [g], 'free_per_record', [1., 1., 1.], SETTINGS)
        self.assertLessEqual(free['profile_RMS_V_per_ohm'], known['profile_RMS_V_per_ohm'])

    def test_unknown_card_is_not_silently_selected(self):
        with self.assertRaises(ValueError): kernel.profile_case([], [], 'best', [1.], SETTINGS)

    def test_audit_avoids_new_primary_qr_kernel(self):
        tree = ast.parse((HERE / 'audit.py').read_text())
        self.assertNotIn('kernel', [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)])

    def test_observed_voltages_are_not_kernel_inputs(self):
        import inspect
        self.assertEqual(list(inspect.signature(kernel.qr_profile).parameters), ['blocks', 'rank_guard'])
        self.assertEqual(common.model.features([0., 1., 2.], [1., 2., 1.], 100)[0][0], [0.] * 10)

    def test_binding_and_duplicate_json_tampering_are_refused(self):
        with tempfile.TemporaryDirectory(prefix='en02-excitation-unit-') as directory:
            root = Path(directory); p = root / 'tiny.json'; p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError): common.load(p)
            with self.assertRaises(ValueError): common.check_files(root, {'../escape': '0' * 64})


if __name__ == '__main__': unittest.main()
