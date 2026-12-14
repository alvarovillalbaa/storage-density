from fractions import Fraction as Q
from pathlib import Path
import sys
from unittest import TestCase

from audit_minimum import RawBus, ledger
from headroom import Window
from minimum import FirstCut, bus_calculator, candidates, connected, limiting_work, lower_arms

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "stanford-temperature-rate-v1"))
try:
    from curves import Chord, Profile
finally:
    sys.path.pop(0)


def cell(*voltages):
    return Chord.make(tuple(map(Q, range(len(voltages)))), tuple(map(Q, voltages)))


class MinimumTests(TestCase):
    def test_disconnected_first_hit_intervals_stay_separate(self):
        w = [Window(Q(0), Q(1), True), Window(Q(1), Q(2), False), Window(Q(3), Q(4), False)]
        self.assertEqual(connected(w), [Window(Q(0), Q(2), True), Window(Q(3), Q(4), False)])
        cells = {1: connected(w), 2: [Window(Q(2), Q(4), False)]}
        exact = [p for p in candidates(cells, Q(4)) if p.charge == p.left == 2][0]
        self.assertEqual(exact, FirstCut(2, 2, (1,), ((2, True, 2),)))

    def test_right_open_cut_at_a_rising_floor_can_continue(self):
        cells = {1: cell(4, 3, 2, 2), 2: cell(4, "3.3", 3, 2), 3: cell(4, 4, 5, 3)}
        bus = bus_calculator(cells, Profile, Q(0), {1: Q(1), 2: Q(2), 3: Q(3)})
        event = FirstCut(Q(1), Q(1), (1,), ((Q(1), True, 2), (Q(3), False, 3)))
        self.assertEqual(limiting_work(cells, event, Q(4), Q(0), bus), (Q("6.75"), Q("2.5"), True))
        profiles = {group: RawBus(tuple(map(Q,range(4))), [sum(cells[k].profile.volts[j] for k in group) for j in range(4)])
                    for group in ((2, 3), (3,))}
        self.assertEqual(ledger(cells,profiles.__getitem__,event,Q(4),Q(0)), (Q("6.75"), Q("2.5"), True))

    def test_instant_drop_to_the_floor_stops_service_at_that_instant(self):
        cells = {1: cell(4, 3, 2, 2), 2: cell(4, "3.3", 3, 2), 3: cell(4, 4, 5, 3)}
        bus = bus_calculator(cells, Profile, Q(0), {1: Q(1), 2: Q(2), 3: Q(3)})
        event = FirstCut(Q(1), Q(1), (1,), ((Q(1), False, 2), (Q(3), False, 3)))
        self.assertEqual(limiting_work(cells, event, Q(4), Q(0), bus), (0, 1, False))

    def test_open_cut_after_service_ends_does_not_affect_attainment(self):
        cells = {1: cell(4, 3, 2, 2), 2: cell(5, "4.5", 4, 3)}
        bus = bus_calculator(cells, Profile, Q(0), {1: Q(1), 2: Q(3)})
        event = FirstCut(Q(1), Q(1), (1,), ((Q("2.5"), True, 2),))
        self.assertEqual(limiting_work(cells, event, Q("4.25"), Q(0), bus), (Q("2.1875"), Q("1.5"), False))

    def test_latest_first_charge_minimizes_two_monotone_curves(self):
        cells = {1: cell(4, 3, 2), 2: cell(5, 4, 3)}
        late = {1: Q(1), 2: Q(2)}
        label = (Q("0.1"), Q(3), Q(0))
        row = lower_arms(cells, Profile, late, Q(3), {label: "guaranteed_gain"})[label]
        self.assertEqual(row["infimum_Wh"], Q("2.88"))
        self.assertTrue(row["attained"])
