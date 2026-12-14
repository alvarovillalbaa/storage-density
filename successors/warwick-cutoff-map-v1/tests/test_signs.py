from fractions import Fraction as Q
import unittest

from signs import contrast, independent, runs, shared, sign


class SignTests(unittest.TestCase):
    def test_cross_products_keep_extreme_directions(self):
        self.assertEqual(contrast([(1, 3), (2, 4), (4, 5), (1, 2)]), (2, 19))
        self.assertEqual(sign((2, 19)), "positive")
        self.assertEqual(sign((-4, -1)), "negative")
        self.assertEqual(sign((-4, 0)), "unresolved")
        self.assertEqual(sign(contrast([(0, 3), (1, 2), (1, 2), (1, 2)])), "unsupported")

    def test_common_shift_does_not_break_common_sign(self):
        points = range(80, 121)
        flat = {x: (Q(10),) for x in points}
        cold = {x: (200 - Q(x) + 2,) for x in points}
        actual = {x: (200 - Q(x),) for x in points}
        roles = [flat, cold, flat, actual]
        self.assertEqual(independent(roles, 100, 101, 10), "both_signs")
        self.assertEqual(shared({x: "positive" for x in points}, 100, 101, 10), "positive")

    def test_shared_witness_must_be_reachable_from_every_cutoff(self):
        labels = {v: "unresolved" for v in range(95, 106)}
        labels[95], labels[103] = "negative", "positive"
        self.assertEqual(shared(labels, 100, 101, 5), "unresolved")
        labels[96] = "negative"
        self.assertEqual(shared(labels, 100, 101, 5), "both_signs")

    def test_repeats_can_admit_reversed_sign_without_fabrication(self):
        flat = lambda *values: {x: values for x in range(3)}
        fixed = [flat(10), flat(9), flat(10), flat(7)]
        self.assertEqual(independent(fixed, 0, 1, 0), "positive")
        fixed[1] = flat(9, 5)
        self.assertEqual(independent(fixed, 0, 1, 0), "both_signs")

    def test_runs_preserve_final_boundary(self):
        self.assertEqual(runs({1: "a", 2: "a", 3: "b", 4: None}), [[1, 3, "a"], [3, 4, "b"]])
