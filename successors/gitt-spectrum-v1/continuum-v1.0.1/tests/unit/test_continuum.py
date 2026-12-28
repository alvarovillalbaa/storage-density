"""T2 authored source/dual pairs;no empirical cohort is read."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import record

class ContinuumControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = record.common.numerical()
        cls.secondary = record.common.numerical(secondary=True)
        cls.p = record.load(record.HERE/'protocol.json')

    def fixture(self, q=None):
        a, y = [F(0), F(1, 2), F(1)], [F(1), F(2), F(0)]
        if q is None:
            q = [[0, F(-1, 4)], [1, F(1, 2)], [2, F(-1, 4)]]
        proposal = {'rates_x': ['1'], 'masses_V': ['0'], 'offset_relative_to_last_V': '0', 'raw_signed_weights': record.pack(q)}
        primal = self.primary.primal(proposal, a, y)
        cover = self.primary.inherited.kernel.cover(q, a, self.p)
        weights = self.primary.inherited.kernel.repair(q, cover['B_upper'], len(y))
        certificate = {'primal': primal, 'cover': cover, 'repaired_weights': weights,
                       'all_rate_error_lower_V': sum(w*y[i] for i, w in weights)}
        return record.pack(certificate), proposal, a, y

    def check(self, f):
        c, proposal, a, y = f
        return self.secondary.certificate(c, proposal, a, y, self.p)

    def test_nonconcave_source_has_positive_all_rate_lower(self):
        upper, lower = self.check(self.fixture())
        self.assertGreater(lower, F(1, 2))
        self.assertLessEqual(lower, upper)

    def test_empty_dual_remains_zero(self):
        self.assertEqual(self.check(self.fixture([]))[1], 0)

    def test_positive_endpoint_moment_repairs_to_zero(self):
        f = self.fixture([[0, F(1, 2)], [2, F(-1, 2)]])
        self.assertEqual(F(f[0]['cover']['B_upper']), F(1, 2))
        self.assertEqual(self.check(f)[1], 0)

    def test_forged_zero_cover_bound_refused(self):
        f = self.fixture([[0, F(1, 2)], [2, F(-1, 2)]])
        f[0]['cover']['B_upper'] = '0'
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_missing_infinite_tail_refused(self):
        f = self.fixture()
        f[0]['cover']['breakpoints_x'].pop()
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_missing_zero_endpoint_refused(self):
        f = self.fixture()
        f[0]['cover']['breakpoints_x'].pop(0)
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_wrong_repair_weights_refused(self):
        f = self.fixture()
        f[0]['repaired_weights'] = []
        with self.assertRaises(AssertionError):
            self.check(f)

    def test_enlarged_objective_refused(self):
        f = self.fixture()
        f[0]['all_rate_error_lower_V'] = '3'
        with self.assertRaises(AssertionError):
            self.check(f)

if __name__ == '__main__':
    unittest.main()
