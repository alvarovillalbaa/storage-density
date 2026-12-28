"""Check exact line-envelope minimization and pairwise optimality certificates."""

from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_temperature import Profile, points
from audit_temperature import precompute, verify_card
from temperature import constraints, fit, union


class TemperatureTests(unittest.TestCase):
    def test_constant_temperature_term_can_reconcile_nonlinear_current(self):
        rates = tuple(map(Q, (1, 2, 3, 4)))
        theta = tuple(i**2 for i in rates)
        chamber = tuple(Q(0) for _ in rates)
        beta = Q(1, 100)
        voltage = tuple(4 - i / 100 + beta * t for i, t in zip(rates, theta, strict=True))
        lines = constraints([(Q(0), voltage, theta, chamber)], rates)["cell_temperature"]
        box = Q(1, 200)
        model = fit(lines, box, Q(1, 100))
        self.assertEqual(model["free"]["beta_V_per_K"], beta)
        self.assertEqual(model["free"]["residual_V"], 0)
        self.assertEqual(model["bounded"]["beta_V_per_K"], box)
        widths, rows = precompute([(voltage, theta, theta)], rates, 0)
        verify_card(model, [rows], widths, box, Q(1, 100))

    def test_unbounded_optimal_halfline_and_touching_cell_objectives(self):
        box = Q(5)
        half = fit({Q(0): Q(2), Q(-1): Q(3)}, box, Q(2))
        self.assertEqual(half["free"]["beta_V_per_K"], 1)
        combined = union(({Q(0): Q(2), Q(-1): Q(3)}, {Q(1): Q(3)}))
        joint = fit(combined, box, Q(2))
        self.assertEqual(joint["free"]["beta_V_per_K"], 0)
        self.assertEqual(joint["free"]["residual_V"], 3)

    def test_end_aligned_cutoff_crops_smallest_remaining_charge(self):
        a = Profile((Q(0), Q(4)), (Q(4), Q(2)))
        b = Profile((Q(0), Q(5)), (Q(4), Q(2)))
        grid = points([(a, a, a), (b, b, b)], [Q(2), Q(5, 2)], True, True)
        self.assertEqual([row[0] for row in grid], [Q(5, 2), Q(4)])
        self.assertEqual(grid[0][1], (Q(13, 4), Q(3)))

    def test_hull_matches_all_pairwise_crossings_on_random_profiles(self):
        rng = Random(27)
        for _ in range(40):
            lines = {Q(rng.randint(-8, 8)): Q(rng.randint(-8, 8)) for _ in range(15)}
            lines[Q(0)] = max(Q(0), lines.get(Q(0), Q(0)))
            box, limit = Q(4, 3), Q(1, 100)
            probes = {Q(0), *((b - z) / (w - a) for (a, b), (w, z) in combinations(lines.items(), 2))}
            reference = lambda x: max(b + m * x for m, b in lines.items())
            summary = fit(lines, box, limit)
            self.assertEqual(summary["free"]["residual_V"], min(map(reference, probes)))
            self.assertEqual(summary["bounded"]["residual_V"],
                             min(map(reference, {-box, box, *(p for p in probes if abs(p) <= box)})))
