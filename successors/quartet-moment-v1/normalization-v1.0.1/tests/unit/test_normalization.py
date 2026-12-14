import importlib.util
from math import lcm
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import record
sys.path.insert(0, str(record.PARENT))
spec = importlib.util.spec_from_file_location('_qm_original_controls', record.PARENT / 'tests/unit/test_moments.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
MomentTests = old.MomentTests


class NormalizationTests(unittest.TestCase):
    def test_source_denominator_lcm_without_rounding(self):
        traces = record.sources()
        scale = record.load(HERE / 'inputs.json')['integer_voltage_scale_per_V']
        self.assertEqual(scale, lcm(10000, *(v.denominator for t in traces for v in t['voltages'])))
        self.assertTrue(all((v * scale).denominator == 1 for t in traces for v in t['voltages']))
        self.assertTrue(any((v * 10000).denominator != 1 for t in traces for v in t['voltages']))

    def test_budget_scale_preserves_exact_volts(self):
        from fractions import Fraction
        inp = record.load(HERE / 'inputs.json')
        scale = inp['integer_voltage_scale_per_V']
        for text in inp['uniform_error_budgets_V']:
            self.assertEqual(Fraction(int(Fraction(text) * scale), scale), Fraction(text))


if __name__ == '__main__':
    unittest.main()
