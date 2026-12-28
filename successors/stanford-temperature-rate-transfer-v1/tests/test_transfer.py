from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
import unittest

from audit import vertex_bounds
from transfer import Cell, contrast_bounds, correction, donor_groups, verdict


class TransferTest(unittest.TestCase):
    def test_folds_remove_target_and_cross_model_removes_model(self):
        target, sibling, same_label = (
            Cell(m, l, Q(1), Q(0), Q(0), (Q(0), Q(0)), (Q(0), Q(0)))
            for m, l in (("LFP", "1"), ("LFP", "2"), ("NCA", "1")))
        self.assertEqual(donor_groups(target, [target, sibling, same_label]),
                         {"same_model": [sibling], "other_models": [same_label]})

    def test_normalizes_before_taking_the_median(self):
        a = Cell("NCA", "1", Q(2), Q(4), Q(1), (Q(3), Q(5)), (Q(0), Q(2)))
        b = Cell("NMC", "1", Q(4), Q(5), Q(1), (Q(4), Q(6)), (Q(0), Q(2)))
        self.assertEqual(correction(Q(2), [a, b]), (Q(-5, 2), (Q(-4), Q(-1))))

    def test_interiors_and_clipping(self):
        self.assertEqual(contrast_bounds((Q(4), Q(5)), (Q(-3), Q(0)), (Q(3), Q(3))), (Q(-2), Q(1)))
        self.assertEqual(contrast_bounds((Q(-3), Q(-2)), (Q(-4), Q(-1)), (Q(1), Q(2))), (0, 0))
        self.assertEqual(verdict((Q(-5), Q(0))), "unresolved")

    def test_signed_bounds_match_vertex_partition(self):
        signed = list(combinations_with_replacement(map(Q, (-3, -1, 0, 2, 4)), 2))
        observed = list(combinations_with_replacement(map(Q, (0, 1, 3)), 2))
        for a, c, t in product(signed, signed, observed):
            self.assertEqual(contrast_bounds(a, c, t), vertex_bounds(a, c, t)[:2], (a, c, t))
