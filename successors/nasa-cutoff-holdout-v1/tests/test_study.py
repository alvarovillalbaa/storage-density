from decimal import Decimal
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import study


class HoldoutTests(unittest.TestCase):
    def setUp(self):
        self.source = {'operation_index': 1, 't': [0., 120.], 'v': [3.7, 2.7],
                       'i': [2., 2.], 'ambient_C': 4}
        self.source['trace_sha256'] = study.trace_digest(self.source)
        self.protocol = {'threshold_V': '2.7', 'timely_s': 60}

    def test_right_edge_and_early_crossing_in_both_engines(self):
        weights = {'shape': {'frozen': 1., 'rescaled': 2.}}
        for independent in (False, True):
            with self.subTest(independent=independent):
                if independent:
                    weights = {'shape': {key: Decimal(v) for key, v in weights['shape'].items()}}
                with patch.object(study, 'predict', return_value=[3.7, 2.7]):
                    row = study.evaluate(self.source, weights, {'shape': {}}, None,
                                         self.protocol, independent=independent)
                a, b = row['models']['shape'].values()
                self.assertEqual(a['time_error_s'], 0)
                self.assertAlmostEqual(float(b['time_error_s']), -60)
                self.assertTrue(b['timely'])

    def test_censoring_and_initial_crossing_are_separate(self):
        weights = {'shape': {'frozen': 1.}}
        with patch.object(study, 'predict', return_value=[3.7, 3.0]):
            row = study.evaluate(self.source, weights, {'shape': {}}, None, self.protocol)
        self.assertEqual(row['models']['shape']['frozen']['status'], 'observed_only')
        self.assertEqual(study.summarize([row], weights)['observed'], {'crossed': 1})
        with patch.object(study, 'predict', return_value=[2.6, 2.5]):
            row = study.evaluate({**self.source, 'v': [2.6, 2.4]}, weights,
                                 {'shape': {}}, None, self.protocol)
        self.assertEqual(row['models']['shape']['frozen']['status'], 'at_or_below_initial')

    def test_short_record_is_retained_in_role_counts(self):
        short = {**self.source, 't': [0.], 'i': [2.], 'v': [3.7]}
        weights = {'shape': {'frozen': 1.}}
        row = study.evaluate(short, weights, {'shape': {}}, None, self.protocol)
        self.assertEqual(study.summarize([row], weights)['observed'], {'insufficient_samples': 1})

    def test_duplicate_fingerprint_ignores_cell_operation_index(self):
        self.assertEqual(study.trace_digest({**self.source, 'operation_index': 2}),
                         self.source['trace_sha256'])
        self.assertNotEqual(study.trace_digest({**self.source, 'i': [2., 2.01]}),
                            self.source['trace_sha256'])


if __name__ == '__main__':
    unittest.main()
