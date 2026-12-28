from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atlas import compare, group, prefix, survey
from run import locate


def trace(voltage, current=1):
    return [(Q(n), Q(v), Q(current)) for n, v in enumerate(voltage)]


class AtlasTest(unittest.TestCase):
    def test_first_stop_uses_earliest_crossing_despite_recovery(self):
        p = prefix(trace((4, 3, 4, 3, 2)), Q(1))
        self.assertEqual(p.stop_index(Q(3)), 1)
        self.assertEqual(p.stop_index(Q(29, 10)), 4)
        self.assertEqual(p.bracket(Q(4)), (0, 0))
        self.assertIsNone(p.bracket(Q(19, 10))[1])

    def test_shifted_thresholds_use_outer_energy_endpoints(self):
        p = prefix(trace((4, 3, 2)), Q(1))
        early, late = group([p] * 6, Q(3), Q(1, 10))[:2]
        self.assertEqual((early, late), (0, p.energy[-1]))
        self.assertIsNone(group([p] * 6, Q(2), Q(1, 10)))

    def test_relative_margin_is_strict(self):
        a, b = (Q(111), Q(120), Q(115), Q(115)), (Q(100), Q(100), Q(100), Q(100))
        self.assertEqual(compare(a, b, ('A', 'B'), Q(11, 10)), ('A', 'A', 'A'))
        a = (Q(110), *a[1:])
        self.assertEqual(compare(a, b, ('A', 'B'), Q(11, 10)), ('A', 'A', 'unresolved'))

    def test_atlas_upper_endpoint_can_be_a_distinct_tie(self):
        a = prefix(trace((4, 3, 2), 4), Q(1))
        b = prefix(trace((4, 3, 2), 1), Q(1))
        table, _ = survey({'A': [a] * 6, 'B': [b] * 6}, Q(2), Q(4), Q(0), Q(11, 10))
        row = table['A~B']
        self.assertEqual(locate(row, Q(2))['all_cells'], 'A')
        self.assertEqual(locate(row, Q(4))['all_cells'], 'tie')
        self.assertEqual(row['spans'][-1]['start_V'], 4)
        self.assertTrue(row['spans'][-1]['includes_end'])


if __name__ == '__main__':
    unittest.main()
