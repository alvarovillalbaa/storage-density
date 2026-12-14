from fractions import Fraction as Q
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import enumerate_gains, sweep_levels
from windows import Window, best_gain, censored_cap, gain_window, observed_stop


class GainWindowTests(unittest.TestCase):
    def test_exact_first_arrival_at_left_and_terminal_right(self):
        t, v = [Q(0), Q(10), Q(20)], [Q(4), Q(3), Q(2)]
        self.assertEqual(gain_window(t, v, 3, Q(10), Q(20)), Window(Q(1, 2), Q(1), True))
        self.assertEqual(gain_window(t, v, 3, Q(20), Q(20)), Window(Q(1, 2), Q(1, 2), True))

    def test_repeated_minimum_excludes_the_late_equality(self):
        t, v = list(map(Q, (0, 10, 20, 30))), list(map(Q, (4, 2, 2, 1)))
        self.assertEqual(gain_window(t, v, 3, Q(20), Q(30)), Window(Q(1, 3), Q(1, 2), False))
        self.assertIsNone(gain_window(t, v, 3, Q(15), Q(20)))

    def test_censor_cap_is_strict_and_sweep_preserves_point_optimum(self):
        windows = [Window(Q(2), Q(3), True), Window(Q(3), Q(4), False)]
        cap = censored_cap([Q(4), Q(11, 3)], Q(3))
        self.assertEqual(cap, 3)
        self.assertEqual(best_gain(windows), (Q(3), 2))
        self.assertEqual(best_gain(windows, [cap]), (Q(5, 2), 1))

    def test_seeded_paths_agree_with_forward_crossing_and_partition_enumeration(self):
        rng = Random(581)
        t = list(map(Q, (0, 5, 9, 26, 31, 59)))
        cutoff = Q(3)
        windows = []
        for _ in range(100):
            v = [Q(4), *(Q(rng.randrange(15, 53), 10) for _ in t[1:])]
            a, b = sorted(rng.choices(range(60), k=2))
            window = gain_window(t, v, cutoff, Q(a), Q(b))
            self.assertEqual(window, sweep_levels(t, v, cutoff, Q(a), Q(b)))
            gains = [Q(n, 9) for n in range(30)]
            if window is not None:
                windows.append(window)
                gains += [x for x in (window.low, window.high) if x is not None]
            for g in gains:
                stop = observed_stop(t, [v[0]-g*(v[0]-u) for u in v], cutoff)
                self.assertEqual(window is not None and window.includes(g),
                                 stop is not None and a <= stop <= b)
        for caps in ([], [Q(3, 4), Q(7, 3)]):
            self.assertEqual(best_gain(windows, caps), enumerate_gains(windows, caps))


if __name__ == '__main__':
    unittest.main()
