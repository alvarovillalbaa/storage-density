from fractions import Fraction as Q
from pathlib import Path
import sys
from unittest import TestCase

from bypass import floor_for_gain, service, stages

kernel = Path(__file__).resolve().parents[2] / "stanford-temperature-rate-v1"
sys.path.insert(0, str(kernel))
try:
    from curves import Chord, Profile
finally:
    sys.path.pop(0)


def cell(*voltages):
    return Chord.make(tuple(map(Q, range(len(voltages)))), tuple(map(Q, voltages)))


def configure(cells):
    endpoints = {name: shape.crossing(Q(3))[1] for name, shape in cells.items()}
    return tuple(stages(cells, endpoints, Profile, enabled) for enabled in (False, True))


class BypassTests(TestCase):
    def test_bus_floor_stops_at_voltage_jump_and_losses_close(self):
        cells = {1: cell(4, 3, 2), 2: cell(5, 4, 3)}
        fixed, dynamic = configure(cells)
        a = service(cells, fixed, Q(4), Q(0))
        b = service(cells, dynamic, Q(4), Q(0))
        self.assertEqual(b["status"], "bus_at_stage_start")
        self.assertEqual(a["net_work_Wh"], b["net_work_Wh"])
        self.assertEqual(floor_for_gain(fixed, dynamic, 2, Q(1, 10)), Q(39, 10))
        closed = service(cells, dynamic, Q(0), Q(1, 10))
        self.assertEqual(closed["drop_loss_Wh"], Q(1, 10))
        self.assertEqual(closed["net_work_Wh"], Q(57, 5))

    def test_initial_ties_are_removed_atomically(self):
        cells = {1: cell(3, 4), 2: cell(2, 4), 3: cell(5, 4, 3)}
        fixed, dynamic = configure(cells)
        self.assertEqual(service(cells, fixed, Q(0), Q(0))["net_work_Wh"], 0)
        record = service(cells, dynamic, Q(0), Q(0))
        self.assertEqual(record["segments"][0]["active_cells"], (3,))
        self.assertEqual(record["status"], "all_cells_removed")
        self.assertEqual(record["net_work_Wh"], 8)

    def test_missing_active_cell_support_is_retained_as_censoring(self):
        cells = {1: cell(5, 4), 2: cell(5, 4, 3)}
        fixed, dynamic = configure(cells)
        self.assertIsNone(floor_for_gain(fixed, dynamic, 2, Q(0)))
        record = service(cells, dynamic, Q(0), Q(0))
        self.assertEqual((record["status"], record["through_Ah"], record["net_work_Wh"]), ("right_censored", 1, 9))
