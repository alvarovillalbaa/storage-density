from fractions import Fraction as Q
import unittest

from geometry import Line, Timing, active_intervals, envelope, optimize, overlap
from inputs import constraints, direct_status, discharge_ah
from run import audit_certificate


class GeometryTests(unittest.TestCase):
    def test_envelope_contains_exact_affine_switch(self):
        curve = envelope([Line(Q(1), Q(-2)), Line(Q(0), Q(1)), Line(Q(0), Q(-2))])
        self.assertEqual(curve.starts, (Q(0), Q(1, 3)))
        self.assertEqual(curve.limits(Q(0), Q(2, 3)), (Q(1, 3), Q(1)))

    def test_isolated_maximum_between_seed_weights(self):
        a, b = Line(Q(1), Q(0)), Line(Q(0), Q(3))
        cases = [Timing(None, line, envelope([line])) for line in (a, b)]
        solved = optimize(cases, (), {"mixture_seed_divisions": 2, "max_relaxation_depth": 1})
        self.assertEqual((solved["timely"], solved["mixture"], solved["inverse_magnitude"]),
                         (2, Q(1, 3), Q(1)))
        self.assertEqual(audit_certificate(cases, (), solved["certificate"], 2), 2)
        censor = envelope([a])
        self.assertEqual(overlap(active_intervals(cases, (censor,), Q(1, 3)))[0], 0)

    def test_open_early_bound_prevents_plateau_or_recrossing_credit(self):
        row = {"status": "crossed", "time": [Q(0), Q(1), Q(2), Q(3)],
               "drops": [Q(0), Q(1), Q(0), Q(2)], "charge": [Q(0)] * 4,
               "start": Q(2), "end": Q(3), "stop": Q(5, 2)}
        case = constraints(row)
        self.assertEqual(active_intervals([case], (), Q(0)), [(Q(1), Q(2), True)])
        arm = {"mixture": Q(0), "inverse_magnitude": Q(1)}
        self.assertEqual(direct_status(row, arm), "too_early")
        arm["inverse_magnitude"] = Q(2)
        self.assertEqual(direct_status(row, arm), "timely")

    def test_extracted_charge_keeps_units_and_clips_current(self):
        t = list(map(Q, (17, 3617, 7217)))
        self.assertEqual(discharge_ah(t, (-1, 2, 0)), [Q(0), Q(1), Q(2)])


if __name__ == "__main__":
    unittest.main()
