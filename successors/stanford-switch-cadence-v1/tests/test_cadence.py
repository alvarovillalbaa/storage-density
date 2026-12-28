from fractions import Fraction as Q
import unittest

from audit_cadence import covers
from cadence import gap, guard, missing_phase, sublevel_windows
from run_cadence import latency


def discharge(*samples):
    return latency.base.Trace([(Q(t), Q(v), Q(1)) for t, v in samples])


class CadenceTests(unittest.TestCase):
    def test_wrapping_arc_leaves_interior_gap(self):
        windows = [(Q(3, 4), Q(5, 4))]
        self.assertEqual(gap(iter(windows), Q(1)), Q(1, 2))
        self.assertFalse(covers(windows, Q(1)))

    def test_adjacent_phase_endpoints_cover_closed_circle(self):
        windows = [(Q(0), Q(3, 5)), (Q(8, 5), Q(2))]
        self.assertIsNone(gap(iter(windows), Q(1)))
        self.assertTrue(covers(windows, Q(1)))
        self.assertEqual(gap([(Q(3), Q(3))], Q(1)), Q(1, 2))

    def test_monotone_decay_pays_one_full_period(self):
        trace = discharge((0, 4), (4, 2))
        case = guard(trace, Q(2), Q(1, 2), Q(1, 2), Q(1, 40), 1000)
        self.assertEqual(case["minimum_mV"], 3525)
        self.assertEqual(case["last_period_mV"], 3525)
        self.assertIsNotNone(missing_phase(trace, Q(3, 2), Q(1, 2), 3524, Q(1, 40), 1000))

    def test_short_deadline_has_phases_without_a_read_at_any_threshold(self):
        trace = discharge((0, 4), (4, 2))
        case = guard(trace, Q(2), Q(0), Q(3), Q(0), 1000)
        self.assertIsNone(case["minimum_mV"])
        self.assertEqual(case["fail_phase_s"], Q(5, 2))
        self.assertEqual(guard(trace, Q(2), Q(0), Q(2), Q(0), 1000)["minimum_mV"], 4000)

    def test_disjoint_windows_improve_over_last_period(self):
        trace = discharge((0, 3), ("0.6", 3), ("1.1", 4), ("1.6", 3), (2, 3))
        case = guard(trace, Q(2), Q(0), Q(1), Q(0), 1000)
        self.assertEqual(case["minimum_mV"], 3000)
        self.assertEqual(case["last_period_mV"], 4000)
        self.assertEqual(list(sublevel_windows(trace, Q(2), Q(3))), [(Q(0), Q(3, 5)), (Q(8, 5), Q(2))])

    def test_final_segment_is_clipped_before_projecting(self):
        trace = discharge((0, 4), (1, 2), (2, 4))
        self.assertEqual(list(sublevel_windows(trace, Q(5, 4), Q(3))), [(Q(1, 2), Q(5, 4))])
        self.assertEqual(list(sublevel_windows(trace, Q(1, 4), Q(3))), [])
