from fractions import Fraction as Q
import unittest

from alignment import graph, solve
from run_alignment import choose
from audit_alignment import check_graph


class AlignmentTests(unittest.TestCase):
    def test_exact_minimum_and_maximum_initial_offsets(self):
        limits = {(0, 1): Q(2), (1, 0): Q(-5)}
        record = solve(limits, 2, 2)
        self.assertEqual(record["offset_span_mAh"], [2, 5])
        self.assertEqual(check_graph(record, limits, [], 2, Q(1), None)[1], 4)

    def test_voltage_order_can_conflict_with_current_in_one_record(self):
        samples = [{"label_min": 4, "delay_s": 60, "integrated_mAh": (Q(i), Q(i)),
                    "voltage_mV": Q(3900 + i * 20)} for i in (1, 2)]
        links = graph([4], samples, Q(5), Q(64))
        self.assertEqual(solve(links, 3, 1)["status"], "excluded")

    def test_finite_matching_voltage_uses_constructive_curve(self):
        samples = [{"label_min": 4, "delay_s": 60, "integrated_mAh": (Q(i), Q(i)),
                    "voltage_mV": Q(3900 - i * 50)} for i in (1, 2)]
        links = graph([4], samples, Q(5), Q(64))
        record = solve(links, 3, 1)
        self.assertEqual(record["offset_span_mAh"], [0, 0])
        self.assertEqual(check_graph(record, links, samples, 1, Q(5), Q(64))[2], 4)

    def test_first_rest_run_does_not_borrow_from_later_islands(self):
        rows = [(Q(i), Q(a), Q(3900)) for i, a in enumerate((1, 0, 0, 1, 0, 0, 0))]
        self.assertEqual(choose(rows, {"source_last": 0}, len(rows), Q("0.01"), [1, 3]),
                         [(1, 1, 2), (3, 1, None)])
