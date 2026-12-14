"""Pseudo-fluid development tests; no registered source-card outcomes."""
from decimal import Decimal as D, localcontext, getcontext, setcontext, Inexact
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import flash
import helmholtz_minimum as hm
import study

CARD = {'species': {name: {'Tc_K': tc, 'pc_Pa': '5000000', 'acentric': '0.1'}
                    for name, tc in zip(flash.SPECIES, ['100', '200', '800'])}}
ZERO = [['0'] * 3 for _ in range(3)]
Q = flash.phase.recipe('0.8')


class FlashTests(unittest.TestCase):
    def test_rachford_analytic_and_monotone(self):
        with localcontext(flash.context()):
            beta, x, y = flash.rachford([D('.25'), D('.25'), D('.5')], [D(2), D(2), D('.5')])
            self.assertLess(abs(beta - D('.5')), D('1e-58'))
            self.assertLess(abs(sum(x) - 1), D('1e-58'))
            self.assertLess(abs(sum(y) - 1), D('1e-58'))
            for z, a, b in zip([D('.25'), D('.25'), D('.5')], x, y):
                self.assertLess(abs(z - (1-beta)*a - beta*b), D('1e-80'))

    def test_noninterior_K_is_not_admitted(self):
        for K in ([D(2)]*3, [D('.5')]*3, [D(0), D(1), D(2)]):
            with self.assertRaises(ValueError):
                flash.rachford([D('.2'), D('.3'), D('.5')], K)

    def test_seed_expansion_for_liquid_rich_and_vapor_rich_bulk(self):
        with localcontext(flash.context()):
            for z in ([D('.001'),D('.002'),D('.997')], [D('.7'),D('.299'),D('.001')]):
                K, count = flash.interior_seed(z, [D(2),D(3),D('.5')])
                self.assertGreater(count, 0)
                beta, _, _ = flash.rachford(z, K)
                self.assertTrue(0 < beta < 1)
            with self.assertRaises(ValueError):
                flash.interior_seed([D('.2'),D('.3'),D('.5')], [D(2)]*3)

    def test_second_derivative_jet(self):
        with localcontext(hm.context()):
            x, y = hm.variable(2, 0), hm.variable(3, 1)
            v = x*y + x.ln() + y/x
            self.assertEqual(v.d[:2], [D('2.75'), D('2.5')])
            self.assertEqual(v.h[0][0], D('.5'))
            self.assertEqual(v.h[0][1], D('.75'))
            self.assertEqual(v.h[1][0], D('.75'))

    def test_fixed_P_Hessian_Euler_symmetry_and_difference(self):
        with localcontext(hm.context()):
            n = list(map(D, ['0.00001', '0.000005', '0.3']))
            out = hm.phase(D(640), D(2000000), n, CARD, ZERO, True)
            for i in range(3):
                self.assertLess(abs(sum(a*b for a,b in zip(out['H'][i], n))), D('1e-85'))
                for j in range(3):
                    self.assertLess(abs(out['H'][i][j]-out['H'][j][i]), D('1e-85'))
                    step = D('1e-20')
                    a, b = list(n), list(n)
                    a[j] += step
                    b[j] -= step
                    fd = (hm.phase(D(640), D(2000000), a, CARD, ZERO, True)['mu'][i]
                          -hm.phase(D(640), D(2000000), b, CARD, ZERO, True)['mu'][i])/(2*step)
                    self.assertLess(abs(fd-out['H'][i][j])/max(D(1),abs(fd)), D('1e-25'))

    def test_independent_stationarity_and_exact_material_balance(self):
        a = flash.solve('640', '2000000', Q, CARD, ZERO)
        b = hm.minimize('640', '2000000', Q, CARD, ZERO)
        with localcontext(hm.context()):
            for z, l, v, independent in zip(map(F,Q), map(F,a['liquid_amounts_exact']), map(F,a['vapor_amounts_exact']), b['liquid_amounts']):
                self.assertEqual(l+v, z)
                self.assertLess(abs(hm.dec(l)-independent), D('1e-28'))
            self.assertLess(max(map(abs,a['mu_L_minus_V_over_RT'])), D('1e-35'))
            self.assertLess(max(map(abs,b['mu_L_minus_V_over_RT'])), D('1e-35'))
            self.assertLess(abs(a['G_mix_over_RT_per_mol_feed']-b['G_mix_over_RT_per_mol_feed']), D('1e-35'))
            self.assertLess(b['liquid_Z'], b['vapor_Z'])
            hm.cholesky(b['H_amounts_fixed_P'])

    def test_invalid_simplex(self):
        for q in (['1','1','1'], ['0','1/2','1/2']):
            with self.assertRaises(ValueError):
                flash.solve('640','2000000',q,CARD,ZERO)
            with self.assertRaises(ValueError):
                hm.minimize('640','2000000',q,CARD,ZERO)

    def test_private_context(self):
        expected = flash.solve('640','2000000',Q,CARD,ZERO)
        old = getcontext().copy()
        try:
            getcontext().prec = 8
            getcontext().traps[Inexact] = True
            self.assertEqual(flash.solve('640','2000000',Q,CARD,ZERO), expected)
            self.assertEqual(getcontext().prec, 8)
        finally:
            setcontext(old)

    def test_strict_JSON(self):
        for raw in ('{"x":1,"x":2}', '{"x":NaN}'):
            with self.assertRaises(ValueError):
                study.load(raw)

    def test_exposed_selection_and_exact_diagnostic_grid(self):
        _, protocol, prior = study.sources()
        self.assertEqual(len(study.selected(prior)), 21)
        fixture = {'liquid': {'composition_exact': list(flash.phase.recipe('0.4'))},
                   'vapor': {'composition_exact': list(flash.phase.recipe('0.6'))}}
        grid = study.grid(protocol, fixture)
        self.assertEqual(len(grid), len(set(grid)))
        self.assertEqual(len(grid[:91]), 91)
        self.assertTrue(all(sum(q)==1 and min(q)>=0 for q in grid))


if __name__ == '__main__':
    unittest.main()
