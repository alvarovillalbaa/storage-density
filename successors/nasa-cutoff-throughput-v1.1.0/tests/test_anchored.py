from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nasa-cutoff-throughput-v1"))
from anchored import Interval, max_overlap, restrict, solve, union_append, verify
from geometry import Line, Timing, envelope, optimize


class AnchoredTests(unittest.TestCase):
    def test_isolated_kink_and_censor(self):
        one, three_w = Line(Q(1), Q(0)), Line(Q(0), Q(3))
        timing = [Timing(None, line, envelope([line])) for line in (one, three_w)]
        args = {"mixture_seed_divisions": 2, "max_relaxation_depth": 1}
        for censor, expected in (((), 2), ((envelope([one]),), 1)):
            result = solve(timing, censor, args)
            self.assertEqual(result["timely"], expected)
            self.assertEqual(result["timely"], optimize(timing, censor, args)["timely"])
            self.assertEqual(verify(timing, censor, result["certificate"], expected), 2)

    def test_interval_open_endpoints(self):
        initial = Interval(Q(0), Q(1))
        left = restrict(initial, Q(1, 2), Q(-1), True)
        right = restrict(initial, Q(-1, 2), Q(1), False)
        self.assertEqual(max_overlap([left, right])[0], 1)
        parts = [left]
        union_append(parts, right)
        self.assertEqual(parts, [initial])
        left_closed = restrict(initial, Q(1, 2), Q(-1), False)
        self.assertEqual(max_overlap([left_closed, right]), (2, Q(1, 2)))


if __name__ == "__main__":
    unittest.main()
