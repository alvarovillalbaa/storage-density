from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import record


class SourceTests(unittest.TestCase):
    def test_parent_result_admission_preserves_complete_grid(self):
        protocol = record.load(record.SCIENCE/'protocol.json')
        views, states = record.sources(protocol)
        self.assertEqual(len(views),147)
        self.assertEqual(len(states),1470)
        self.assertEqual(sum(v['coexistence_status'] == record.OPEN for v in views),36)

    def test_refuses_threshold_input_vocabulary_as_output(self):
        views = record.load(record.prior.PARENT/'results/study.json')['views']
        altered = deepcopy(views)
        zero = next(v for v in altered if v['coexistence_status'] == 'NO_POSITIVE_CRITICAL_POINT')
        zero['coexistence_status'] = 'EXACT_ZERO'
        with self.assertRaisesRegex(ValueError,'parent result roles'):
            record.dispositions(altered)
