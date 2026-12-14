from fractions import Fraction as Q
from pathlib import Path
import sys
from unittest import TestCase

from audit_work import first_on_chord, reverse_work, work_at

successors = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(successors / name) for name in ("stanford-series-bypass-v1", "stanford-temperature-rate-v1")]
try:
    from curves import Chord, Profile
    from work import Run, intersection, maxima, positive_runs
finally:
    del sys.path[:2]

from headroom import Window


def cell(*voltages):
    return Chord.make(tuple(map(Q, range(len(voltages)))), tuple(map(Q, voltages)))


def case(cells, width, floor):
    endpoints = {k: c.crossing(Q(3))[1] for k, c in cells.items()}
    return maxima(cells, Profile, endpoints, [width], [floor], [Q(0)], Q(3))[width][floor, Q(0)]


class WorkTests(TestCase):
    def test_open_rising_threshold_gives_an_unattained_supremum(self):
        row = case({1: cell(4, "3.2", 3), 2: cell(4, 4, 5, 3)}, Q("0.15"), Q("4.2"))
        self.assertEqual(row["removed"], [1])
        self.assertFalse(row["attained"])
        self.assertEqual((row["first_Ah"], row["through_Ah"], row["supremum_Wh"]), (Q("1.2"), Q("2.4"), Q("5.52")))
        self.assertLess(row["witness_gain_Wh"], row["supremum_Wh"])

    def test_deadline_removes_all_forced_cells(self):
        row = case({1: cell(4, 3, 2), 2: cell(4, 3, 2), 3: cell(5, 4, 3)}, Q(0), Q(3))
        self.assertEqual(row["removed"], [1, 2])
        self.assertTrue(row["attained"])
        self.assertEqual((row["first_Ah"], row["through_Ah"], row["supremum_Wh"]), (1, 2, Q("3.5")))

    def test_first_bus_trip_prevents_using_a_later_run(self):
        row = case({1: cell(4, 5, 3), 2: cell(4, 6, 5, 3)}, Q("0.15"), Q(8))
        self.assertEqual((row["supremum_Wh"], row["through_Ah"]), (0, 0))

    def test_tangent_floor_hits_split_positive_runs(self):
        profile = cell(5, 4, 5, 3).profile
        first, second = positive_runs(profile, Q(4))
        self.assertEqual((first, second), (Run(Q(0), Q(1), True), Run(Q(1), Q("2.5"), False)))
        self.assertIsNone(intersection(second, Window(Q(1), Q(1), True), Q(3)))
        self.assertEqual(intersection(second, Window(Q(1), Q(2), True), Q(3)), (1, Q("1.5")))

    def test_raw_suffix_carries_across_positive_splice_and_stops_at_floor(self):
        chords = [(Q(0), Q(1), Q(5), Q(5)), (Q(1), Q(2), Q(4), Q(4)), (Q(2), Q(3), Q(3), Q(5))]
        recovery, early = reverse_work(chords, Q(4))
        self.assertEqual((work_at(early, Q(0)), early[-1]), (5, 1))
        self.assertEqual((work_at(recovery, Q("2.5")), recovery[-1]), (Q("2.25"), 3))
        self.assertEqual(first_on_chord([(Q(1), Q(3))], [Q(3)], Q("2.5"), Q(3), True), (Q("2.5"), False))
